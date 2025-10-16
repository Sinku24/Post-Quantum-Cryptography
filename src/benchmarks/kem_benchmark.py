"""
ML-KEM (Kyber) Benchmarking Module
Benchmarks all NIST-standardized ML-KEM parameter sets.
"""

import oqs
from typing import Dict, List
from .utils import benchmark_operation, BenchmarkResult, print_benchmark_summary
from .energy_profiler import EnergyProfiler


# NIST FIPS 203 standardized parameter sets
ML_KEM_ALGORITHMS = [
    'Kyber512',   # ML-KEM-512 (NIST Level 1)
    'Kyber768',   # ML-KEM-768 (NIST Level 3)
    'Kyber1024',  # ML-KEM-1024 (NIST Level 5)
]

# Mapping to standard names
ALGORITHM_NAMES = {
    'Kyber512': 'ML-KEM-512',
    'Kyber768': 'ML-KEM-768',
    'Kyber1024': 'ML-KEM-1024',
}


class KEMBenchmark:
    """Benchmark suite for ML-KEM algorithms."""
    
    def __init__(self, algorithm: str, iterations: int = 1000):
        """
        Initialize KEM benchmark.
        
        Args:
            algorithm: One of ML_KEM_ALGORITHMS
            iterations: Number of benchmark iterations
        """
        if algorithm not in ML_KEM_ALGORITHMS:
            raise ValueError(f"Unknown algorithm: {algorithm}. Choose from {ML_KEM_ALGORITHMS}")
        
        self.algorithm = algorithm
        self.algorithm_name = ALGORITHM_NAMES[algorithm]
        self.iterations = iterations
        self.kem = oqs.KeyEncapsulation(algorithm)
        
        # Initialize energy profiler
        self.energy_profiler = EnergyProfiler()
        if self.energy_profiler.energy_available:
            print(f"  ✓ Energy profiling enabled ({self.energy_profiler.platform})")
        
        # Pre-generate keys for encap/decap benchmarks
        self.public_key = None
        self.secret_key = None
        self.ciphertext = None
        self.shared_secret = None
    
    def get_sizes(self) -> Dict[str, int]:
        """Get key and ciphertext sizes."""
        return {
            'public_key_bytes': self.kem.details['length_public_key'],
            'secret_key_bytes': self.kem.details['length_secret_key'],
            'ciphertext_bytes': self.kem.details['length_ciphertext'],
            'shared_secret_bytes': self.kem.details['length_shared_secret'],
        }
    
    def benchmark_keygen(self) -> BenchmarkResult:
        """Benchmark key generation."""
        print(f"Benchmarking {self.algorithm_name} - Key Generation...")
        
        def keygen_op():
            return self.kem.generate_keypair()
        
        stats = benchmark_operation(keygen_op, iterations=self.iterations)
        
        # Add energy profiling if available
        if self.energy_profiler.energy_available:
            energy_result = self.energy_profiler.measure_energy(keygen_op, iterations=100)
            if energy_result.get('energy_available'):
                stats['energy_per_op_mj'] = energy_result.get('energy_per_op_mj', 0)
                stats['average_power_w'] = energy_result.get('average_power_w', 0)
                print(f"  Energy: {stats['energy_per_op_mj']:.3f} mJ/op, Power: {stats['average_power_w']:.2f} W")
        
        # Store keys for subsequent operations
        # liboqs-python generate_keypair() returns only the public key; secret via export_secret_key()
        self.public_key = keygen_op()
        self.secret_key = self.kem.export_secret_key()
        
        result = BenchmarkResult(
            algorithm=self.algorithm_name,
            operation='KeyGen',
            **{k: v for k, v in stats.items() if k != 'raw_timings'}
        )
        
        print_benchmark_summary(result)
        return result
    
    def benchmark_encapsulation(self) -> BenchmarkResult:
        """Benchmark encapsulation."""
        if self.public_key is None:
            self.public_key = self.kem.generate_keypair()
        self.secret_key = self.kem.export_secret_key()
        
        print(f"Benchmarking {self.algorithm_name} - Encapsulation...")
        
        def encap_op():
            return self.kem.encap_secret(self.public_key)
        
        stats = benchmark_operation(encap_op, iterations=self.iterations)
        
        # Add energy profiling if available
        if self.energy_profiler.energy_available:
            energy_result = self.energy_profiler.measure_energy(encap_op, iterations=100)
            if energy_result.get('energy_available'):
                stats['energy_per_op_mj'] = energy_result.get('energy_per_op_mj', 0)
                stats['average_power_w'] = energy_result.get('average_power_w', 0)
                print(f"  Energy: {stats['energy_per_op_mj']:.3f} mJ/op, Power: {stats['average_power_w']:.2f} W")
        
        # Store ciphertext for decap
        self.ciphertext, self.shared_secret = encap_op()
        
        result = BenchmarkResult(
            algorithm=self.algorithm_name,
            operation='Encapsulation',
            **{k: v for k, v in stats.items() if k != 'raw_timings'}
        )
        
        print_benchmark_summary(result)
        return result
    
    def benchmark_decapsulation(self) -> BenchmarkResult:
        """Benchmark decapsulation."""
        if self.ciphertext is None:
            if self.public_key is None:
                self.public_key = self.kem.generate_keypair()
        self.ciphertext, _ = self.kem.encap_secret(self.public_key)
        
        print(f"Benchmarking {self.algorithm_name} - Decapsulation...")
        
        def decap_op():
            # liboqs-python decap_secret takes only the ciphertext; secret key is internal
            return self.kem.decap_secret(self.ciphertext)
        
        stats = benchmark_operation(decap_op, iterations=self.iterations)
        
        # Add energy profiling if available
        if self.energy_profiler.energy_available:
            energy_result = self.energy_profiler.measure_energy(decap_op, iterations=100)
            if energy_result.get('energy_available'):
                stats['energy_per_op_mj'] = energy_result.get('energy_per_op_mj', 0)
                stats['average_power_w'] = energy_result.get('average_power_w', 0)
                print(f"  Energy: {stats['energy_per_op_mj']:.3f} mJ/op, Power: {stats['average_power_w']:.2f} W")
        
        result = BenchmarkResult(
            algorithm=self.algorithm_name,
            operation='Decapsulation',
            **{k: v for k, v in stats.items() if k != 'raw_timings'}
        )
        
        print_benchmark_summary(result)
        return result
    
    def benchmark_all(self) -> List[BenchmarkResult]:
        """Run all KEM benchmarks."""
        results = []
        results.append(self.benchmark_keygen())
        results.append(self.benchmark_encapsulation())
        results.append(self.benchmark_decapsulation())
        return results


def benchmark_all_kem_algorithms(iterations: int = 1000) -> List[BenchmarkResult]:
    """
    Benchmark all ML-KEM parameter sets.
    
    Args:
        iterations: Number of iterations per operation
    
    Returns:
        List of BenchmarkResult objects
    """
    all_results = []
    
    for algorithm in ML_KEM_ALGORITHMS:
        print(f"\n{'#'*60}")
        print(f"# Starting benchmark: {ALGORITHM_NAMES[algorithm]}")
        print(f"{'#'*60}\n")
        
        benchmark = KEMBenchmark(algorithm, iterations)
        results = benchmark.benchmark_all()
        
        # Add size information to results
        sizes = benchmark.get_sizes()
        for result in results:
            result.sizes = sizes
        
        all_results.extend(results)
    
    return all_results


def get_kem_sizes() -> Dict[str, Dict[str, int]]:
    """Get size information for all ML-KEM algorithms."""
    sizes = {}
    for algorithm in ML_KEM_ALGORITHMS:
        kem = oqs.KeyEncapsulation(algorithm)
        sizes[ALGORITHM_NAMES[algorithm]] = {
            'public_key': kem.details['length_public_key'],
            'secret_key': kem.details['length_secret_key'],
            'ciphertext': kem.details['length_ciphertext'],
            'shared_secret': kem.details['length_shared_secret'],
        }
    return sizes
