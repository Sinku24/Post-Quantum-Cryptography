"""
Hybrid Cryptography Benchmarks
Benchmark hybrid schemes combining classical and PQC algorithms for transition period.
"""

import time
import tracemalloc
from typing import Dict, List, Tuple
from cryptography.hazmat.primitives.asymmetric import rsa, ec, x25519
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.backends import default_backend
import oqs


class HybridBenchmark:
    """Benchmark hybrid cryptographic schemes."""
    
    def __init__(self, iterations: int = 1000):
        self.iterations = iterations
        self.warmup = 100
    
    def benchmark_hybrid_kem(self, classical_alg: str, pqc_alg: str) -> Dict:
        """
        Benchmark hybrid KEM (Classical + PQC).
        
        Args:
            classical_alg: 'X25519', 'RSA-2048', 'RSA-3072'
            pqc_alg: 'Kyber512', 'Kyber768', 'Kyber1024'
        """
        print(f"  Benchmarking Hybrid KEM: {classical_alg} + {pqc_alg}...")
        
        # Initialize PQC KEM
        pqc_kem = oqs.KeyEncapsulation(pqc_alg)
        
        # Benchmark key generation
        keygen_times = []
        for _ in range(self.warmup):
            self._hybrid_keygen(classical_alg, pqc_kem)
        
        for _ in range(self.iterations):
            start = time.perf_counter()
            classical_keys, pqc_public, pqc_secret = self._hybrid_keygen(classical_alg, pqc_kem)
            end = time.perf_counter()
            keygen_times.append((end - start) * 1_000_000)
        
        # Generate keys for encap/decap benchmarks
        classical_keys, pqc_public, pqc_secret = self._hybrid_keygen(classical_alg, pqc_kem)
        
        # Benchmark encapsulation
        encap_times = []
        for _ in range(self.warmup):
            self._hybrid_encap(classical_alg, classical_keys, pqc_kem, pqc_public)
        
        for _ in range(self.iterations):
            start = time.perf_counter()
            classical_shared, pqc_ciphertext, pqc_shared = self._hybrid_encap(
                classical_alg, classical_keys, pqc_kem, pqc_public
            )
            end = time.perf_counter()
            encap_times.append((end - start) * 1_000_000)
        
        # Benchmark decapsulation
        decap_times = []
        for _ in range(self.warmup):
            self._hybrid_decap(classical_alg, classical_keys, pqc_kem, pqc_secret, pqc_ciphertext)
        
        for _ in range(self.iterations):
            start = time.perf_counter()
            combined_secret = self._hybrid_decap(
                classical_alg, classical_keys, pqc_kem, pqc_secret, pqc_ciphertext
            )
            end = time.perf_counter()
            decap_times.append((end - start) * 1_000_000)
        
        # Memory profiling
        tracemalloc.start()
        classical_keys, pqc_public, pqc_secret = self._hybrid_keygen(classical_alg, pqc_kem)
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        memory_kb = peak / 1024
        
        # Calculate sizes
        if classical_alg == 'X25519':
            classical_pk_size = 32
            classical_sk_size = 32
            classical_ct_size = 32
        else:  # RSA
            key_size = int(classical_alg.split('-')[1])
            classical_pk_size = key_size // 8
            classical_sk_size = key_size // 8
            classical_ct_size = key_size // 8
        
        return {
            'algorithm': f'{classical_alg}+{pqc_alg}',
            'keygen_times': keygen_times,
            'encap_times': encap_times,
            'decap_times': decap_times,
            'memory_kb': memory_kb,
            'public_key_size': classical_pk_size + len(pqc_public),
            'secret_key_size': classical_sk_size + len(pqc_secret),
            'ciphertext_size': classical_ct_size + len(pqc_ciphertext)
        }
    
    def benchmark_hybrid_signature(self, classical_alg: str, pqc_alg: str) -> Dict:
        """
        Benchmark hybrid signatures (Classical + PQC).
        
        Args:
            classical_alg: 'ECDSA-P256', 'ECDSA-P384', 'RSA-2048'
            pqc_alg: 'Dilithium2', 'Dilithium3', 'Dilithium5'
        """
        print(f"  Benchmarking Hybrid Signature: {classical_alg} + {pqc_alg}...")
        
        # Initialize PQC signature
        pqc_sig = oqs.Signature(pqc_alg)
        
        # Benchmark key generation
        keygen_times = []
        for _ in range(self.warmup):
            self._hybrid_sig_keygen(classical_alg, pqc_sig)
        
        for _ in range(self.iterations):
            start = time.perf_counter()
            classical_keys, pqc_public, pqc_secret = self._hybrid_sig_keygen(classical_alg, pqc_sig)
            end = time.perf_counter()
            keygen_times.append((end - start) * 1_000_000)
        
        # Generate keys for sign/verify benchmarks
        classical_keys, pqc_public, pqc_secret = self._hybrid_sig_keygen(classical_alg, pqc_sig)
        message = b"Test message for hybrid signature"
        
        # Benchmark signing
        sign_times = []
        for _ in range(self.warmup):
            self._hybrid_sign(classical_alg, classical_keys, pqc_sig, pqc_secret, message)
        
        for _ in range(self.iterations):
            start = time.perf_counter()
            classical_sig, pqc_signature = self._hybrid_sign(
                classical_alg, classical_keys, pqc_sig, pqc_secret, message
            )
            end = time.perf_counter()
            sign_times.append((end - start) * 1_000_000)
        
        # Benchmark verification
        verify_times = []
        for _ in range(self.warmup):
            self._hybrid_verify(classical_alg, classical_keys, pqc_sig, pqc_public, message, classical_sig, pqc_signature)
        
        for _ in range(self.iterations):
            start = time.perf_counter()
            result = self._hybrid_verify(
                classical_alg, classical_keys, pqc_sig, pqc_public, message, classical_sig, pqc_signature
            )
            end = time.perf_counter()
            verify_times.append((end - start) * 1_000_000)
        
        # Memory profiling
        tracemalloc.start()
        classical_keys, pqc_public, pqc_secret = self._hybrid_sig_keygen(classical_alg, pqc_sig)
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        memory_kb = peak / 1024
        
        return {
            'algorithm': f'{classical_alg}+{pqc_alg}',
            'keygen_times': keygen_times,
            'sign_times': sign_times,
            'verify_times': verify_times,
            'memory_kb': memory_kb,
            'public_key_size': self._get_classical_pk_size(classical_alg) + len(pqc_public),
            'secret_key_size': self._get_classical_sk_size(classical_alg) + len(pqc_secret),
            'signature_size': len(classical_sig) + len(pqc_signature)
        }
    
    def _hybrid_keygen(self, classical_alg: str, pqc_kem) -> Tuple:
        """Generate hybrid KEM keys."""
        # Generate PQC keys
        pqc_public = pqc_kem.generate_keypair()
        pqc_secret = pqc_kem.export_secret_key()
        
        # Generate classical keys
        if classical_alg == 'X25519':
            classical_private = x25519.X25519PrivateKey.generate()
            classical_public = classical_private.public_key()
            classical_keys = (classical_private, classical_public)
        else:  # RSA
            key_size = int(classical_alg.split('-')[1])
            classical_private = rsa.generate_private_key(
                public_exponent=65537,
                key_size=key_size,
                backend=default_backend()
            )
            classical_public = classical_private.public_key()
            classical_keys = (classical_private, classical_public)
        
        return classical_keys, pqc_public, pqc_secret
    
    def _hybrid_encap(self, classical_alg: str, classical_keys, pqc_kem, pqc_public) -> Tuple:
        """Perform hybrid encapsulation."""
        # PQC encapsulation
        pqc_ciphertext, pqc_shared_secret = pqc_kem.encap_secret(pqc_public)
        
        # Classical key exchange
        if classical_alg == 'X25519':
            # For X25519, generate ephemeral key and perform exchange
            ephemeral_private = x25519.X25519PrivateKey.generate()
            classical_shared = ephemeral_private.exchange(classical_keys[1])
        else:  # RSA - simulate with public key serialization
            classical_shared = classical_keys[1].public_bytes(
                encoding=serialization.Encoding.DER,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )[:32]  # Take first 32 bytes as shared secret simulation
        
        # Combine secrets (in practice, use KDF)
        combined_secret = classical_shared + pqc_shared_secret
        
        return classical_shared, pqc_ciphertext, pqc_shared_secret
    
    def _hybrid_decap(self, classical_alg: str, classical_keys, pqc_kem, pqc_secret, pqc_ciphertext) -> bytes:
        """Perform hybrid decapsulation."""
        # PQC decapsulation
        pqc_shared_secret = pqc_kem.decap_secret(pqc_ciphertext)
        
        # Classical key exchange (simplified)
        if classical_alg == 'X25519':
            classical_shared = classical_keys[0].exchange(classical_keys[1])
        else:  # RSA
            classical_shared = classical_keys[1].public_bytes(
                encoding=serialization.Encoding.DER,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )[:32]
        
        # Combine secrets
        combined_secret = classical_shared + pqc_shared_secret
        return combined_secret
    
    def _hybrid_sig_keygen(self, classical_alg: str, pqc_sig) -> Tuple:
        """Generate hybrid signature keys."""
        # Generate PQC keys
        pqc_public = pqc_sig.generate_keypair()
        pqc_secret = pqc_sig.export_secret_key()
        
        # Generate classical keys
        if 'ECDSA' in classical_alg:
            curve_name = classical_alg.split('-')[1]
            curves = {
                'P256': ec.SECP256R1(),
                'P384': ec.SECP384R1(),
                'P521': ec.SECP521R1()
            }
            classical_private = ec.generate_private_key(curves[curve_name], default_backend())
            classical_public = classical_private.public_key()
        else:  # RSA
            key_size = int(classical_alg.split('-')[1])
            classical_private = rsa.generate_private_key(
                public_exponent=65537,
                key_size=key_size,
                backend=default_backend()
            )
            classical_public = classical_private.public_key()
        
        return (classical_private, classical_public), pqc_public, pqc_secret
    
    def _hybrid_sign(self, classical_alg: str, classical_keys, pqc_sig, pqc_secret, message: bytes) -> Tuple:
        """Create hybrid signature."""
        # PQC signature
        pqc_signature = pqc_sig.sign(message)
        
        # Classical signature
        if 'ECDSA' in classical_alg:
            classical_sig = classical_keys[0].sign(message, ec.ECDSA(hashes.SHA256()))
        else:  # RSA
            from cryptography.hazmat.primitives.asymmetric import padding
            classical_sig = classical_keys[0].sign(
                message,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
        
        return classical_sig, pqc_signature
    
    def _hybrid_verify(self, classical_alg: str, classical_keys, pqc_sig, pqc_public, 
                       message: bytes, classical_sig: bytes, pqc_signature: bytes) -> bool:
        """Verify hybrid signature."""
        # Verify PQC signature
        pqc_valid = pqc_sig.verify(message, pqc_signature, pqc_public)
        
        # Verify classical signature
        try:
            if 'ECDSA' in classical_alg:
                classical_keys[1].verify(classical_sig, message, ec.ECDSA(hashes.SHA256()))
                classical_valid = True
            else:  # RSA
                from cryptography.hazmat.primitives.asymmetric import padding
                classical_keys[1].verify(
                    classical_sig,
                    message,
                    padding.PSS(
                        mgf=padding.MGF1(hashes.SHA256()),
                        salt_length=padding.PSS.MAX_LENGTH
                    ),
                    hashes.SHA256()
                )
                classical_valid = True
        except:
            classical_valid = False
        
        return pqc_valid and classical_valid
    
    def _get_classical_pk_size(self, classical_alg: str) -> int:
        """Get classical public key size estimate."""
        if 'ECDSA-P256' in classical_alg:
            return 65
        elif 'ECDSA-P384' in classical_alg:
            return 97
        elif 'ECDSA-P521' in classical_alg:
            return 133
        elif 'RSA' in classical_alg:
            key_size = int(classical_alg.split('-')[1])
            return key_size // 8
        return 0
    
    def _get_classical_sk_size(self, classical_alg: str) -> int:
        """Get classical secret key size estimate."""
        if 'ECDSA-P256' in classical_alg:
            return 32
        elif 'ECDSA-P384' in classical_alg:
            return 48
        elif 'ECDSA-P521' in classical_alg:
            return 66
        elif 'RSA' in classical_alg:
            key_size = int(classical_alg.split('-')[1])
            return key_size // 8
        return 0


def benchmark_all_hybrid_schemes(iterations: int = 1000) -> List[Dict]:
    """Benchmark all hybrid cryptographic schemes."""
    print("\n" + "="*60)
    print("HYBRID CRYPTOGRAPHY BENCHMARKS")
    print("="*60 + "\n")
    
    benchmark = HybridBenchmark(iterations)
    results = []
    
    # Hybrid KEM schemes
    hybrid_kem_schemes = [
        ('X25519', 'Kyber512'),
        ('X25519', 'Kyber768'),
        ('X25519', 'Kyber1024'),
        ('RSA-2048', 'Kyber768'),
        ('RSA-3072', 'Kyber1024'),
    ]
    
    print("Hybrid KEM Schemes:")
    for classical, pqc in hybrid_kem_schemes:
        try:
            result = benchmark.benchmark_hybrid_kem(classical, pqc)
            
            # Calculate statistics
            keygen_median = sorted(result['keygen_times'])[len(result['keygen_times'])//2]
            encap_median = sorted(result['encap_times'])[len(result['encap_times'])//2]
            decap_median = sorted(result['decap_times'])[len(result['decap_times'])//2]
            
            results.append({
                'type': 'Hybrid-KEM',
                'algorithm': result['algorithm'],
                'keygen_median_us': keygen_median,
                'encap_median_us': encap_median,
                'decap_median_us': decap_median,
                'memory_kb': result['memory_kb'],
                'public_key_size': result['public_key_size'],
                'secret_key_size': result['secret_key_size'],
                'ciphertext_size': result['ciphertext_size']
            })
            
            print(f"  ✓ {result['algorithm']}: KeyGen={keygen_median:.2f}μs, Encap={encap_median:.2f}μs, Decap={decap_median:.2f}μs")
        except Exception as e:
            print(f"  ✗ {classical}+{pqc}: {str(e)}")
    
    # Hybrid signature schemes
    hybrid_sig_schemes = [
        ('ECDSA-P256', 'Dilithium2'),
        ('ECDSA-P384', 'Dilithium3'),
        ('ECDSA-P256', 'Dilithium3'),
        ('RSA-2048', 'Dilithium2'),
        ('RSA-3072', 'Dilithium3'),
    ]
    
    print("\nHybrid Signature Schemes:")
    for classical, pqc in hybrid_sig_schemes:
        try:
            result = benchmark.benchmark_hybrid_signature(classical, pqc)
            
            # Calculate statistics
            keygen_median = sorted(result['keygen_times'])[len(result['keygen_times'])//2]
            sign_median = sorted(result['sign_times'])[len(result['sign_times'])//2]
            verify_median = sorted(result['verify_times'])[len(result['verify_times'])//2]
            
            results.append({
                'type': 'Hybrid-Signature',
                'algorithm': result['algorithm'],
                'keygen_median_us': keygen_median,
                'sign_median_us': sign_median,
                'verify_median_us': verify_median,
                'memory_kb': result['memory_kb'],
                'public_key_size': result['public_key_size'],
                'secret_key_size': result['secret_key_size'],
                'signature_size': result['signature_size']
            })
            
            print(f"  ✓ {result['algorithm']}: KeyGen={keygen_median:.2f}μs, Sign={sign_median:.2f}μs, Verify={verify_median:.2f}μs")
        except Exception as e:
            print(f"  ✗ {classical}+{pqc}: {str(e)}")
    
    print("\n" + "="*60)
    print("HYBRID BENCHMARKS COMPLETE")
    print("="*60 + "\n")
    
    return results
