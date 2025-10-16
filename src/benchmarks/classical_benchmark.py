"""
Classical Cryptography Benchmarks
Benchmark RSA and ECDSA for comparison with PQC algorithms.
"""

import time
import tracemalloc
from typing import Dict, List
from cryptography.hazmat.primitives.asymmetric import rsa, ec, padding
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend


class ClassicalBenchmark:
    """Benchmark classical cryptographic algorithms."""
    
    def __init__(self, iterations: int = 1000):
        self.iterations = iterations
        self.warmup = 100
    
    def benchmark_rsa_keygen(self, key_size: int) -> Dict:
        """Benchmark RSA key generation."""
        print(f"  Benchmarking RSA-{key_size} KeyGen...")
        
        def keygen():
            return rsa.generate_private_key(
                public_exponent=65537,
                key_size=key_size,
                backend=default_backend()
            )
        
        # Warmup
        for _ in range(self.warmup):
            keygen()
        
        # Measure
        times = []
        for _ in range(self.iterations):
            start = time.perf_counter()
            key = keygen()
            end = time.perf_counter()
            times.append((end - start) * 1_000_000)  # Convert to microseconds
        
        # Memory
        tracemalloc.start()
        key = keygen()
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        memory_kb = peak / 1024
        
        return {
            'times': times,
            'memory_kb': memory_kb,
            'key': key
        }
    
    def benchmark_rsa_operations(self, key_size: int) -> Dict:
        """Benchmark RSA encryption and decryption."""
        print(f"  Benchmarking RSA-{key_size} Encrypt/Decrypt...")
        
        # Generate key
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=key_size,
            backend=default_backend()
        )
        public_key = private_key.public_key()
        
        message = b"Test message for encryption"
        
        # Benchmark encryption
        def encrypt():
            return public_key.encrypt(
                message,
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )
        
        # Warmup
        for _ in range(self.warmup):
            ciphertext = encrypt()
        
        # Measure encryption
        encrypt_times = []
        for _ in range(self.iterations):
            start = time.perf_counter()
            ciphertext = encrypt()
            end = time.perf_counter()
            encrypt_times.append((end - start) * 1_000_000)
        
        # Benchmark decryption
        def decrypt():
            return private_key.decrypt(
                ciphertext,
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )
        
        # Warmup
        for _ in range(self.warmup):
            decrypt()
        
        # Measure decryption
        decrypt_times = []
        for _ in range(self.iterations):
            start = time.perf_counter()
            plaintext = decrypt()
            end = time.perf_counter()
            decrypt_times.append((end - start) * 1_000_000)
        
        return {
            'encrypt_times': encrypt_times,
            'decrypt_times': decrypt_times,
            'ciphertext_size': len(ciphertext)
        }
    
    def benchmark_ecdsa_keygen(self, curve_name: str) -> Dict:
        """Benchmark ECDSA key generation."""
        print(f"  Benchmarking ECDSA-{curve_name} KeyGen...")
        
        # Map curve names
        curves = {
            'P256': ec.SECP256R1(),
            'P384': ec.SECP384R1(),
            'P521': ec.SECP521R1()
        }
        curve = curves[curve_name]
        
        def keygen():
            return ec.generate_private_key(curve, default_backend())
        
        # Warmup
        for _ in range(self.warmup):
            keygen()
        
        # Measure
        times = []
        for _ in range(self.iterations):
            start = time.perf_counter()
            key = keygen()
            end = time.perf_counter()
            times.append((end - start) * 1_000_000)
        
        # Memory
        tracemalloc.start()
        key = keygen()
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        memory_kb = peak / 1024
        
        return {
            'times': times,
            'memory_kb': memory_kb,
            'key': key
        }
    
    def benchmark_ecdsa_operations(self, curve_name: str) -> Dict:
        """Benchmark ECDSA signing and verification."""
        print(f"  Benchmarking ECDSA-{curve_name} Sign/Verify...")
        
        # Map curve names
        curves = {
            'P256': ec.SECP256R1(),
            'P384': ec.SECP384R1(),
            'P521': ec.SECP521R1()
        }
        curve = curves[curve_name]
        
        # Generate key
        private_key = ec.generate_private_key(curve, default_backend())
        public_key = private_key.public_key()
        
        message = b"Test message for signing"
        
        # Benchmark signing
        def sign():
            return private_key.sign(message, ec.ECDSA(hashes.SHA256()))
        
        # Warmup
        for _ in range(self.warmup):
            signature = sign()
        
        # Measure signing
        sign_times = []
        for _ in range(self.iterations):
            start = time.perf_counter()
            signature = sign()
            end = time.perf_counter()
            sign_times.append((end - start) * 1_000_000)
        
        # Benchmark verification
        def verify():
            try:
                public_key.verify(signature, message, ec.ECDSA(hashes.SHA256()))
                return True
            except:
                return False
        
        # Warmup
        for _ in range(self.warmup):
            verify()
        
        # Measure verification
        verify_times = []
        for _ in range(self.iterations):
            start = time.perf_counter()
            result = verify()
            end = time.perf_counter()
            verify_times.append((end - start) * 1_000_000)
        
        return {
            'sign_times': sign_times,
            'verify_times': verify_times,
            'signature_size': len(signature)
        }


def benchmark_all_classical_algorithms(iterations: int = 1000) -> List[Dict]:
    """Benchmark all classical algorithms."""
    print("\n" + "="*60)
    print("CLASSICAL CRYPTOGRAPHY BENCHMARKS")
    print("="*60 + "\n")
    
    benchmark = ClassicalBenchmark(iterations)
    results = []
    
    # RSA benchmarks
    for key_size in [2048, 3072, 4096]:
        print(f"\nRSA-{key_size}:")
        
        # Key generation
        keygen_result = benchmark.benchmark_rsa_keygen(key_size)
        keygen_times = keygen_result['times']
        
        results.append({
            'algorithm': f'RSA-{key_size}',
            'operation': 'KeyGen',
            'iterations': iterations,
            'median_us': sorted(keygen_times)[len(keygen_times)//2],
            'mean_us': sum(keygen_times) / len(keygen_times),
            'min_us': min(keygen_times),
            'max_us': max(keygen_times),
            'memory_kb': keygen_result['memory_kb']
        })
        
        # Encrypt/Decrypt
        ops_result = benchmark.benchmark_rsa_operations(key_size)
        
        results.append({
            'algorithm': f'RSA-{key_size}',
            'operation': 'Encrypt',
            'iterations': iterations,
            'median_us': sorted(ops_result['encrypt_times'])[len(ops_result['encrypt_times'])//2],
            'mean_us': sum(ops_result['encrypt_times']) / len(ops_result['encrypt_times']),
            'min_us': min(ops_result['encrypt_times']),
            'max_us': max(ops_result['encrypt_times']),
            'ciphertext_size': ops_result['ciphertext_size']
        })
        
        results.append({
            'algorithm': f'RSA-{key_size}',
            'operation': 'Decrypt',
            'iterations': iterations,
            'median_us': sorted(ops_result['decrypt_times'])[len(ops_result['decrypt_times'])//2],
            'mean_us': sum(ops_result['decrypt_times']) / len(ops_result['decrypt_times']),
            'min_us': min(ops_result['decrypt_times']),
            'max_us': max(ops_result['decrypt_times'])
        })
    
    # ECDSA benchmarks
    for curve in ['P256', 'P384', 'P521']:
        print(f"\nECDSA-{curve}:")
        
        # Key generation
        keygen_result = benchmark.benchmark_ecdsa_keygen(curve)
        keygen_times = keygen_result['times']
        
        results.append({
            'algorithm': f'ECDSA-{curve}',
            'operation': 'KeyGen',
            'iterations': iterations,
            'median_us': sorted(keygen_times)[len(keygen_times)//2],
            'mean_us': sum(keygen_times) / len(keygen_times),
            'min_us': min(keygen_times),
            'max_us': max(keygen_times),
            'memory_kb': keygen_result['memory_kb']
        })
        
        # Sign/Verify
        ops_result = benchmark.benchmark_ecdsa_operations(curve)
        
        results.append({
            'algorithm': f'ECDSA-{curve}',
            'operation': 'Sign',
            'iterations': iterations,
            'median_us': sorted(ops_result['sign_times'])[len(ops_result['sign_times'])//2],
            'mean_us': sum(ops_result['sign_times']) / len(ops_result['sign_times']),
            'min_us': min(ops_result['sign_times']),
            'max_us': max(ops_result['sign_times']),
            'signature_size': ops_result['signature_size']
        })
        
        results.append({
            'algorithm': f'ECDSA-{curve}',
            'operation': 'Verify',
            'iterations': iterations,
            'median_us': sorted(ops_result['verify_times'])[len(ops_result['verify_times'])//2],
            'mean_us': sum(ops_result['verify_times']) / len(ops_result['verify_times']),
            'min_us': min(ops_result['verify_times']),
            'max_us': max(ops_result['verify_times'])
        })
    
    print("\n" + "="*60)
    print("CLASSICAL BENCHMARKS COMPLETE")
    print("="*60 + "\n")
    
    return results
