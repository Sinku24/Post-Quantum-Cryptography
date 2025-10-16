"""
Machine Learning Performance Prediction
Train ML models to predict cryptographic algorithm performance based on system specs.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import pickle
from pathlib import Path


@dataclass
class SystemSpecs:
    """System specification parameters."""
    cpu_cores: int
    cpu_freq_ghz: float
    cache_mb: int
    ram_gb: int
    architecture: str  # 'x86_64', 'ARM', 'RISC-V'
    os_type: str  # 'Linux', 'Windows', 'macOS'


class PerformancePredictor:
    """ML-based performance prediction for cryptographic algorithms."""
    
    def __init__(self):
        self.models = {}
        self.scalers = {}
        self.feature_names = [
            'cpu_cores', 'cpu_freq_ghz', 'cache_mb', 'ram_gb',
            'arch_x86', 'arch_arm', 'os_linux', 'os_windows',
            'security_level', 'key_size', 'is_kem'
        ]
    
    def prepare_features(self, system: SystemSpecs, algorithm: str) -> np.ndarray:
        """
        Prepare feature vector for prediction.
        
        Features:
        - System: CPU cores, frequency, cache, RAM
        - Architecture: x86/ARM encoding
        - OS: Linux/Windows encoding
        - Algorithm: Security level, key size, type (KEM/Sig)
        """
        # System features
        features = [
            system.cpu_cores,
            system.cpu_freq_ghz,
            system.cache_mb,
            system.ram_gb
        ]
        
        # Architecture encoding (one-hot)
        features.append(1 if system.architecture == 'x86_64' else 0)
        features.append(1 if system.architecture == 'ARM' else 0)
        
        # OS encoding (one-hot)
        features.append(1 if system.os_type == 'Linux' else 0)
        features.append(1 if system.os_type == 'Windows' else 0)
        
        # Algorithm features
        security_level, key_size, is_kem = self._parse_algorithm(algorithm)
        features.extend([security_level, key_size, is_kem])
        
        return np.array(features).reshape(1, -1)
    
    def _parse_algorithm(self, algorithm: str) -> Tuple[int, int, int]:
        """Parse algorithm string to extract features."""
        # Security level
        if '512' in algorithm or '44' in algorithm or '2048' in algorithm or 'P256' in algorithm:
            security_level = 1
        elif '768' in algorithm or '65' in algorithm or '3072' in algorithm or 'P384' in algorithm:
            security_level = 3
        elif '1024' in algorithm or '87' in algorithm or '4096' in algorithm or 'P521' in algorithm:
            security_level = 5
        else:
            security_level = 2
        
        # Key size (approximate)
        if '512' in algorithm:
            key_size = 800
        elif '768' in algorithm:
            key_size = 1184
        elif '1024' in algorithm:
            key_size = 1568
        elif '2048' in algorithm:
            key_size = 2048
        elif '3072' in algorithm:
            key_size = 3072
        elif '4096' in algorithm:
            key_size = 4096
        elif 'P256' in algorithm:
            key_size = 256
        elif 'P384' in algorithm:
            key_size = 384
        elif 'P521' in algorithm:
            key_size = 521
        else:
            key_size = 1000
        
        # Type: KEM or Signature
        is_kem = 1 if ('KEM' in algorithm or 'Kyber' in algorithm or 'RSA' in algorithm) else 0
        
        return security_level, key_size, is_kem
    
    def train_models(self, benchmark_results: List[Dict], system_info: Dict):
        """
        Train ML models on benchmark results.
        
        Uses simple linear regression for interpretability.
        In production, could use Random Forest or XGBoost.
        """
        print("\n" + "="*60)
        print("TRAINING ML PERFORMANCE MODELS")
        print("="*60 + "\n")
        
        # Extract system specs
        system = SystemSpecs(
            cpu_cores=system_info.get('cpu_count', 8),
            cpu_freq_ghz=system_info.get('cpu_freq_mhz', 3000) / 1000,
            cache_mb=16,  # Assume 16MB cache
            ram_gb=system_info.get('total_memory_gb', 16),
            architecture='x86_64',  # Assume x86_64
            os_type='Linux' if system_info.get('os', 'posix') == 'posix' else 'Windows'
        )
        
        # Prepare training data
        X_keygen, y_keygen = [], []
        X_operation, y_operation = [], []
        
        for result in benchmark_results:
            # Handle both BenchmarkResult objects and dicts
            if hasattr(result, 'algorithm'):
                algorithm = result.algorithm
                operation = result.operation
                median_us = result.median_us
                
                # Extract data based on operation type
                features = self.prepare_features(system, algorithm).flatten()
                
                if 'keygen' in operation.lower():
                    X_keygen.append(features)
                    y_keygen.append(median_us)
                elif 'encap' in operation.lower() or 'sign' in operation.lower():
                    X_operation.append(features)
                    y_operation.append(median_us)
            else:
                # Dict format
                algorithm = result.get('algorithm', '')
                features = self.prepare_features(system, algorithm).flatten()
                
                # KeyGen data
                if 'keygen_median_us' in result:
                    X_keygen.append(features)
                    y_keygen.append(result['keygen_median_us'])
                
                # Operation data (encap/sign)
                if 'encap_median_us' in result:
                    X_operation.append(features)
                    y_operation.append(result['encap_median_us'])
                elif 'sign_median_us' in result:
                    X_operation.append(features)
                    y_operation.append(result['sign_median_us'])
        
        # Train models using simple linear regression
        if X_keygen:
            X_keygen = np.array(X_keygen)
            y_keygen = np.array(y_keygen)
            self.models['keygen'] = self._train_linear_model(X_keygen, y_keygen)
            print(f"✓ Trained KeyGen model (R² = {self._calculate_r2(X_keygen, y_keygen, self.models['keygen']):.3f})")
        
        if X_operation:
            X_operation = np.array(X_operation)
            y_operation = np.array(y_operation)
            self.models['operation'] = self._train_linear_model(X_operation, y_operation)
            print(f"✓ Trained Operation model (R² = {self._calculate_r2(X_operation, y_operation, self.models['operation']):.3f})")
        
        print("\n" + "="*60)
        print("ML TRAINING COMPLETE")
        print("="*60 + "\n")
    
    def _train_linear_model(self, X: np.ndarray, y: np.ndarray) -> Dict:
        """Train simple linear regression model."""
        # Add bias term
        X_with_bias = np.c_[np.ones(X.shape[0]), X]
        
        # Solve normal equation: w = (X^T X)^-1 X^T y
        try:
            weights = np.linalg.lstsq(X_with_bias, y, rcond=None)[0]
        except:
            # Fallback to pseudo-inverse
            weights = np.dot(np.linalg.pinv(X_with_bias), y)
        
        return {'weights': weights, 'mean': np.mean(y), 'std': np.std(y)}
    
    def _calculate_r2(self, X: np.ndarray, y: np.ndarray, model: Dict) -> float:
        """Calculate R² score."""
        X_with_bias = np.c_[np.ones(X.shape[0]), X]
        y_pred = np.dot(X_with_bias, model['weights'])
        
        ss_res = np.sum((y - y_pred) ** 2)
        ss_tot = np.sum((y - np.mean(y)) ** 2)
        
        return 1 - (ss_res / ss_tot) if ss_tot > 0 else 0
    
    def predict(self, system: SystemSpecs, algorithm: str, operation: str = 'keygen') -> float:
        """
        Predict performance for given system and algorithm.
        
        Args:
            system: System specifications
            algorithm: Algorithm name
            operation: 'keygen', 'operation'
        
        Returns:
            Predicted time in microseconds
        """
        if operation not in self.models:
            return None
        
        features = self.prepare_features(system, algorithm)
        X_with_bias = np.c_[np.ones(features.shape[0]), features]
        
        prediction = np.dot(X_with_bias, self.models[operation]['weights'])[0]
        
        # Ensure positive prediction
        return max(prediction, 1.0)
    
    def predict_all_operations(self, system: SystemSpecs, algorithm: str) -> Dict:
        """Predict all operations for an algorithm."""
        predictions = {}
        
        for operation in ['keygen', 'operation']:
            pred = self.predict(system, algorithm, operation)
            if pred is not None:
                predictions[operation] = pred
        
        return predictions
    
    def compare_systems(self, systems: List[SystemSpecs], algorithm: str) -> pd.DataFrame:
        """Compare predicted performance across different systems."""
        results = []
        
        for system in systems:
            predictions = self.predict_all_operations(system, algorithm)
            
            results.append({
                'System': f"{system.cpu_cores}C/{system.cpu_freq_ghz}GHz/{system.architecture}",
                'CPU Cores': system.cpu_cores,
                'CPU Freq (GHz)': system.cpu_freq_ghz,
                'Architecture': system.architecture,
                'KeyGen (μs)': predictions.get('keygen', 0),
                'Operation (μs)': predictions.get('operation', 0)
            })
        
        return pd.DataFrame(results)
    
    def find_optimal_system(self, algorithm: str, budget: float, 
                           available_systems: List[Tuple[SystemSpecs, float]]) -> Tuple[SystemSpecs, float]:
        """
        Find optimal system for given algorithm within budget.
        
        Args:
            algorithm: Algorithm to optimize for
            budget: Maximum budget in USD
            available_systems: List of (SystemSpecs, cost) tuples
        
        Returns:
            Best system and its predicted performance
        """
        best_system = None
        best_performance = float('inf')
        
        for system, cost in available_systems:
            if cost <= budget:
                predictions = self.predict_all_operations(system, algorithm)
                total_time = predictions.get('keygen', 0) + predictions.get('operation', 0)
                
                if total_time < best_performance:
                    best_performance = total_time
                    best_system = system
        
        return best_system, best_performance
    
    def save_models(self, output_dir: Path):
        """Save trained models to disk."""
        output_dir.mkdir(parents=True, exist_ok=True)
        
        with open(output_dir / 'ml_models.pkl', 'wb') as f:
            pickle.dump({
                'models': self.models,
                'scalers': self.scalers,
                'feature_names': self.feature_names
            }, f)
        
        print(f"✓ Models saved to {output_dir / 'ml_models.pkl'}")
    
    def load_models(self, model_path: Path):
        """Load trained models from disk."""
        with open(model_path, 'rb') as f:
            data = pickle.load(f)
            self.models = data['models']
            self.scalers = data['scalers']
            self.feature_names = data['feature_names']
        
        print(f"✓ Models loaded from {model_path}")


def generate_performance_predictions(benchmark_results: List[Dict], system_info: Dict,
                                    output_dir: Path) -> Dict:
    """
    Generate performance predictions for various system configurations.
    
    Returns:
        Dictionary with predictions and analysis
    """
    print("\n" + "="*60)
    print("ML PERFORMANCE PREDICTION")
    print("="*60 + "\n")
    
    # Train predictor
    predictor = PerformancePredictor()
    predictor.train_models(benchmark_results, system_info)
    
    # Define test systems
    test_systems = [
        SystemSpecs(4, 2.5, 8, 8, 'x86_64', 'Linux'),
        SystemSpecs(8, 3.5, 16, 16, 'x86_64', 'Linux'),
        SystemSpecs(16, 4.0, 32, 32, 'x86_64', 'Linux'),
        SystemSpecs(8, 2.0, 8, 8, 'ARM', 'Linux'),
        SystemSpecs(4, 3.0, 8, 16, 'x86_64', 'Windows'),
    ]
    
    system_names = [
        'Budget (4C/2.5GHz)',
        'Mid-range (8C/3.5GHz)',
        'High-end (16C/4.0GHz)',
        'ARM Server (8C/2.0GHz)',
        'Windows Desktop (4C/3.0GHz)'
    ]
    
    # Generate predictions
    predictions = {}
    
    print("\nPerformance Predictions:")
    for i, (system, name) in enumerate(zip(test_systems, system_names)):
        print(f"\n{name}:")
        
        # Predict for key algorithms
        test_algorithms = ['ML-KEM-768', 'ML-DSA-65', 'RSA-2048', 'ECDSA-P256']
        
        for alg in test_algorithms:
            preds = predictor.predict_all_operations(system, alg)
            if preds:
                keygen = preds.get('keygen', 0)
                operation = preds.get('operation', 0)
                print(f"  {alg:15s} | KeyGen: {keygen:8.2f}μs | Operation: {operation:8.2f}μs")
                
                if alg not in predictions:
                    predictions[alg] = []
                predictions[alg].append({
                    'system': name,
                    'keygen_us': keygen,
                    'operation_us': operation
                })
    
    # Save models
    predictor.save_models(output_dir)
    
    print("\n" + "="*60)
    print("ML PREDICTION COMPLETE")
    print("="*60 + "\n")
    
    return {
        'predictor': predictor,
        'predictions': predictions,
        'test_systems': test_systems,
        'system_names': system_names
    }


def analyze_performance_scaling(predictor: PerformancePredictor, algorithm: str) -> Dict:
    """
    Analyze how performance scales with system resources.
    
    Returns:
        Scaling analysis for CPU cores, frequency, etc.
    """
    base_system = SystemSpecs(8, 3.0, 16, 16, 'x86_64', 'Linux')
    
    analysis = {
        'cpu_cores': [],
        'cpu_freq': [],
        'cache': []
    }
    
    # CPU cores scaling
    for cores in [1, 2, 4, 8, 16, 32]:
        system = SystemSpecs(cores, 3.0, 16, 16, 'x86_64', 'Linux')
        preds = predictor.predict_all_operations(system, algorithm)
        analysis['cpu_cores'].append({
            'cores': cores,
            'keygen_us': preds.get('keygen', 0),
            'operation_us': preds.get('operation', 0)
        })
    
    # CPU frequency scaling
    for freq in [1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5]:
        system = SystemSpecs(8, freq, 16, 16, 'x86_64', 'Linux')
        preds = predictor.predict_all_operations(system, algorithm)
        analysis['cpu_freq'].append({
            'freq_ghz': freq,
            'keygen_us': preds.get('keygen', 0),
            'operation_us': preds.get('operation', 0)
        })
    
    # Cache scaling
    for cache in [4, 8, 16, 32, 64]:
        system = SystemSpecs(8, 3.0, cache, 16, 'x86_64', 'Linux')
        preds = predictor.predict_all_operations(system, algorithm)
        analysis['cache'].append({
            'cache_mb': cache,
            'keygen_us': preds.get('keygen', 0),
            'operation_us': preds.get('operation', 0)
        })
    
    return analysis
