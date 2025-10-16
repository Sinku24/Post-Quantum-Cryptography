"""
ML-DSA (Dilithium) Benchmarking Module
Benchmarks all NIST-standardized ML-DSA parameter sets.
"""

import oqs
from typing import Dict, List
from .utils import benchmark_operation, BenchmarkResult, print_benchmark_summary


# NIST FIPS 204 standardized parameter sets
# Externally we accept Dilithium* aliases, but we will invoke oqs with ML-DSA-* names
ML_DSA_ALGORITHMS = [
    'Dilithium2',  # alias for ML-DSA-44 (NIST Level 2)
    'Dilithium3',  # alias for ML-DSA-65 (NIST Level 3)
    'Dilithium5',  # alias for ML-DSA-87 (NIST Level 5)
]

# Aliases to ML-DSA
SIG_ALIASES = {
    'Dilithium2': 'ML-DSA-44',
    'Dilithium3': 'ML-DSA-65',
    'Dilithium5': 'ML-DSA-87',
}

# Display names (standardized)
ALGORITHM_NAMES = {
    'Dilithium2': 'ML-DSA-44',
    'Dilithium3': 'ML-DSA-65',
    'Dilithium5': 'ML-DSA-87',
    'ML-DSA-44': 'ML-DSA-44',
    'ML-DSA-65': 'ML-DSA-65',
    'ML-DSA-87': 'ML-DSA-87',
}


class SignatureBenchmark:
    """Benchmark suite for ML-DSA algorithms."""
    
    def __init__(self, algorithm: str, iterations: int = 1000, message_size: int = 1024):
        """
        Initialize signature benchmark.
        
        Args:
            algorithm: One of ML_DSA_ALGORITHMS
            iterations: Number of benchmark iterations
            message_size: Size of test message in bytes
        """
        if algorithm not in ML_DSA_ALGORITHMS:
            raise ValueError(f"Unknown algorithm: {algorithm}. Choose from {ML_DSA_ALGORITHMS}")
        
        # Accept both Dilithium* and ML-DSA-* inputs
        self.algorithm = algorithm
        oqs_alg = SIG_ALIASES.get(algorithm, algorithm)
        if oqs_alg not in ALGORITHM_NAMES:
            raise ValueError(f"Unknown algorithm: {algorithm}. Choose from {ML_DSA_ALGORITHMS} or ML-DSA-44/65/87")
        self.algorithm_name = ALGORITHM_NAMES[oqs_alg]
        self.iterations = iterations
        self.message_size = message_size
        self.sig = oqs.Signature(oqs_alg)
        
        # Test message
        self.message = b"X" * message_size
        
        # Pre-generate keys for sign/verify benchmarks
        self.public_key = None
        self.secret_key = None
        self.signature = None
    
    def get_sizes(self) -> Dict[str, int]:
        """Get key and signature sizes."""
        return {
            'public_key_bytes': self.sig.details['length_public_key'],
            'secret_key_bytes': self.sig.details['length_secret_key'],
            'signature_bytes': self.sig.details['length_signature'],
        }
    
    def benchmark_keygen(self) -> BenchmarkResult:
        """Benchmark key generation."""
        print(f"Benchmarking {self.algorithm_name} - Key Generation...")
        
        def keygen_op():
            return self.sig.generate_keypair()
        
        stats = benchmark_operation(keygen_op, iterations=self.iterations)
        
        # Store keys for subsequent operations (generate_keypair returns only public key)
        self.public_key = keygen_op()
        self.secret_key = self.sig.export_secret_key()
        
        result = BenchmarkResult(
            algorithm=self.algorithm_name,
            operation='KeyGen',
            **{k: v for k, v in stats.items() if k != 'raw_timings'}
        )
        
        print_benchmark_summary(result)
        return result
    
    def benchmark_sign(self) -> BenchmarkResult:
        """Benchmark signature generation."""
        if self.secret_key is None:
            self.public_key = self.sig.generate_keypair()
        self.secret_key = self.sig.export_secret_key()
        
        print(f"Benchmarking {self.algorithm_name} - Sign...")
        
        def sign_op():
            # liboqs-python sign() uses the internal secret key; only message is required
            return self.sig.sign(self.message)
        
        stats = benchmark_operation(sign_op, iterations=self.iterations)
        
        # Store signature for verify
        self.signature = sign_op()
        
        result = BenchmarkResult(
            algorithm=self.algorithm_name,
            operation='Sign',
            **{k: v for k, v in stats.items() if k != 'raw_timings'}
        )
        
        print_benchmark_summary(result)
        return result
    
    def benchmark_verify(self) -> BenchmarkResult:
        """Benchmark signature verification."""
        if self.signature is None:
            if self.public_key is None:
                self.public_key = self.sig.generate_keypair()
            # ensure secret is present for this instance
            _ = self.sig.export_secret_key()
            self.signature = self.sig.sign(self.message)
        
        print(f"Benchmarking {self.algorithm_name} - Verify...")
        
        def verify_op():
            is_valid = self.sig.verify(self.message, self.signature, self.public_key)
            assert is_valid, "Signature verification failed!"
            return is_valid
        
        stats = benchmark_operation(verify_op, iterations=self.iterations)
        
        result = BenchmarkResult(
            algorithm=self.algorithm_name,
            operation='Verify',
            **{k: v for k, v in stats.items() if k != 'raw_timings'}
        )
        
        print_benchmark_summary(result)
        return result
    
    def benchmark_all(self) -> List[BenchmarkResult]:
        """Run all signature benchmarks."""
        results = []
        results.append(self.benchmark_keygen())
        results.append(self.benchmark_sign())
        results.append(self.benchmark_verify())
        return results


def benchmark_all_signature_algorithms(iterations: int = 1000, message_size: int = 1024) -> List[BenchmarkResult]:
    """
    Benchmark all ML-DSA parameter sets.
    
    Args:
        iterations: Number of iterations per operation
        message_size: Size of test message in bytes
    
    Returns:
        List of BenchmarkResult objects
    """
    all_results = []
    
    for algorithm in ML_DSA_ALGORITHMS:
        print(f"\n{'#'*60}")
        print(f"# Starting benchmark: {ALGORITHM_NAMES[algorithm]}")
        print(f"{'#'*60}\n")
        
        benchmark = SignatureBenchmark(algorithm, iterations, message_size)
        results = benchmark.benchmark_all()
        
        # Add size information to results
        sizes = benchmark.get_sizes()
        for result in results:
            result.sizes = sizes
        
        all_results.extend(results)
    
    return all_results


def get_signature_sizes() -> Dict[str, Dict[str, int]]:
    """Get size information for all ML-DSA algorithms."""
    sizes = {}
    for algorithm in ML_DSA_ALGORITHMS:
        oqs_alg = SIG_ALIASES.get(algorithm, algorithm)
        sig = oqs.Signature(oqs_alg)
        sizes[ALGORITHM_NAMES[oqs_alg]] = {
            'public_key': sig.details['length_public_key'],
            'secret_key': sig.details['length_secret_key'],
            'signature': sig.details['length_signature'],
        }
    return sizes
