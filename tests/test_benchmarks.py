"""
Unit tests for PQC benchmark suite.
Run with: pytest tests/
"""

import pytest
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from benchmarks import (
    KEMBenchmark,
    SignatureBenchmark,
    get_kem_sizes,
    get_signature_sizes,
    ML_KEM_ALGORITHMS,
    ML_DSA_ALGORITHMS,
)


class TestKEMBenchmark:
    """Test ML-KEM benchmarking functionality."""
    
    def test_kem_initialization(self):
        """Test KEM benchmark initialization."""
        for algorithm in ML_KEM_ALGORITHMS:
            benchmark = KEMBenchmark(algorithm, iterations=10)
            assert benchmark.algorithm == algorithm
            assert benchmark.iterations == 10
    
    def test_invalid_algorithm(self):
        """Test that invalid algorithm raises error."""
        with pytest.raises(ValueError):
            KEMBenchmark('InvalidAlgorithm')
    
    def test_get_sizes(self):
        """Test size retrieval."""
        benchmark = KEMBenchmark('Kyber512', iterations=10)
        sizes = benchmark.get_sizes()
        
        assert 'public_key_bytes' in sizes
        assert 'secret_key_bytes' in sizes
        assert 'ciphertext_bytes' in sizes
        assert 'shared_secret_bytes' in sizes
        
        # Verify expected sizes for Kyber512
        assert sizes['public_key_bytes'] == 800
        assert sizes['secret_key_bytes'] == 1632
        assert sizes['ciphertext_bytes'] == 768
    
    def test_keygen_benchmark(self):
        """Test key generation benchmark."""
        benchmark = KEMBenchmark('Kyber512', iterations=10)
        result = benchmark.benchmark_keygen()
        
        assert result.algorithm == 'ML-KEM-512'
        assert result.operation == 'KeyGen'
        assert result.iterations == 10
        assert result.median_us > 0
        assert result.ops_per_sec > 0
    
    def test_encapsulation_benchmark(self):
        """Test encapsulation benchmark."""
        benchmark = KEMBenchmark('Kyber512', iterations=10)
        result = benchmark.benchmark_encapsulation()
        
        assert result.algorithm == 'ML-KEM-512'
        assert result.operation == 'Encapsulation'
        assert result.median_us > 0
    
    def test_decapsulation_benchmark(self):
        """Test decapsulation benchmark."""
        benchmark = KEMBenchmark('Kyber512', iterations=10)
        result = benchmark.benchmark_decapsulation()
        
        assert result.algorithm == 'ML-KEM-512'
        assert result.operation == 'Decapsulation'
        assert result.median_us > 0


class TestSignatureBenchmark:
    """Test ML-DSA benchmarking functionality."""
    
    def test_signature_initialization(self):
        """Test signature benchmark initialization."""
        for algorithm in ML_DSA_ALGORITHMS:
            benchmark = SignatureBenchmark(algorithm, iterations=10)
            assert benchmark.algorithm == algorithm
            assert benchmark.iterations == 10
    
    def test_invalid_algorithm(self):
        """Test that invalid algorithm raises error."""
        with pytest.raises(ValueError):
            SignatureBenchmark('InvalidAlgorithm')
    
    def test_get_sizes(self):
        """Test size retrieval."""
        benchmark = SignatureBenchmark('Dilithium2', iterations=10)
        sizes = benchmark.get_sizes()
        
        assert 'public_key_bytes' in sizes
        assert 'secret_key_bytes' in sizes
        assert 'signature_bytes' in sizes
        
        # Verify expected sizes for Dilithium2
        assert sizes['public_key_bytes'] == 1312
        assert sizes['secret_key_bytes'] == 2560
    
    def test_keygen_benchmark(self):
        """Test key generation benchmark."""
        benchmark = SignatureBenchmark('Dilithium2', iterations=10)
        result = benchmark.benchmark_keygen()
        
        assert result.algorithm == 'ML-DSA-44'
        assert result.operation == 'KeyGen'
        assert result.iterations == 10
        assert result.median_us > 0
    
    def test_sign_benchmark(self):
        """Test signing benchmark."""
        benchmark = SignatureBenchmark('Dilithium2', iterations=10)
        result = benchmark.benchmark_sign()
        
        assert result.algorithm == 'ML-DSA-44'
        assert result.operation == 'Sign'
        assert result.median_us > 0
    
    def test_verify_benchmark(self):
        """Test verification benchmark."""
        benchmark = SignatureBenchmark('Dilithium2', iterations=10)
        result = benchmark.benchmark_verify()
        
        assert result.algorithm == 'ML-DSA-44'
        assert result.operation == 'Verify'
        assert result.median_us > 0


class TestSizes:
    """Test size information retrieval."""
    
    def test_kem_sizes(self):
        """Test KEM size retrieval."""
        sizes = get_kem_sizes()
        
        assert 'ML-KEM-512' in sizes
        assert 'ML-KEM-768' in sizes
        assert 'ML-KEM-1024' in sizes
        
        # Check ML-KEM-512 sizes
        assert sizes['ML-KEM-512']['public_key'] == 800
        assert sizes['ML-KEM-512']['ciphertext'] == 768
    
    def test_signature_sizes(self):
        """Test signature size retrieval."""
        sizes = get_signature_sizes()
        
        assert 'ML-DSA-44' in sizes
        assert 'ML-DSA-65' in sizes
        assert 'ML-DSA-87' in sizes
        
        # Check ML-DSA-44 sizes
        assert sizes['ML-DSA-44']['public_key'] == 1312
        assert sizes['ML-DSA-44']['secret_key'] == 2560


class TestCorrectness:
    """Test cryptographic correctness."""
    
    def test_kem_correctness(self):
        """Test that encap/decap produces matching shared secrets."""
        import oqs
        
        kem = oqs.KeyEncapsulation('Kyber512')
        public_key, secret_key = kem.generate_keypair()
        ciphertext, shared_secret_encap = kem.encap_secret(public_key)
        shared_secret_decap = kem.decap_secret(ciphertext, secret_key)
        
        assert shared_secret_encap == shared_secret_decap
    
    def test_signature_correctness(self):
        """Test that sign/verify works correctly."""
        import oqs
        
        sig = oqs.Signature('Dilithium2')
        public_key, secret_key = sig.generate_keypair()
        
        message = b"Test message for signature verification"
        signature = sig.sign(message, secret_key)
        
        # Valid signature should verify
        assert sig.verify(message, signature, public_key) == True
        
        # Modified message should fail
        modified_message = b"Modified message"
        assert sig.verify(modified_message, signature, public_key) == False


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
