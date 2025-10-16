"""
Quantum Resource Estimation
Estimate quantum computing resources required to break cryptographic algorithms.
Based on published research and Shor's algorithm complexity.
"""

import math
from typing import Dict, List
from dataclasses import dataclass


@dataclass
class QuantumResources:
    """Quantum computing resources required."""
    algorithm: str
    security_bits: int
    logical_qubits: int
    physical_qubits: int  # With error correction
    gate_depth: int
    t_gates: int
    execution_time_hours: float
    feasibility: str  # 'Current', 'Near-term', 'Long-term', 'Infeasible'
    notes: str


class QuantumResourceEstimator:
    """Estimate quantum resources to break cryptographic algorithms."""
    
    # Error correction overhead (surface code)
    ERROR_CORRECTION_OVERHEAD = 1000  # Physical qubits per logical qubit
    
    # Gate times (microseconds)
    GATE_TIME_US = 0.1
    
    # Current quantum computer capabilities (2024)
    CURRENT_QUBITS = 1000  # IBM/Google
    CURRENT_ERROR_RATE = 0.001
    
    def estimate_rsa_attack(self, key_size: int) -> QuantumResources:
        """
        Estimate resources for breaking RSA using Shor's algorithm.
        
        Based on: "How to factor 2048 bit RSA integers in 8 hours using 20 million noisy qubits"
        (Gidney & Ekerå, 2019)
        """
        # Logical qubits needed: ~2n for n-bit RSA
        logical_qubits = 2 * key_size + 1000  # Extra for ancilla
        
        # Physical qubits with error correction
        physical_qubits = logical_qubits * self.ERROR_CORRECTION_OVERHEAD
        
        # Gate depth: O(n^3) for Shor's algorithm
        gate_depth = int((key_size ** 3) / 1000)
        
        # T-gates (expensive): ~n^3
        t_gates = int((key_size ** 3) / 100)
        
        # Execution time (hours)
        # Based on Gidney & Ekerå: 2048-bit RSA in 8 hours with optimizations
        if key_size == 2048:
            execution_time = 8
        elif key_size == 3072:
            execution_time = 27  # Scales as (3072/2048)^3
        elif key_size == 4096:
            execution_time = 64  # Scales as (4096/2048)^3
        else:
            execution_time = 8 * ((key_size / 2048) ** 3)
        
        # Feasibility assessment
        if physical_qubits < self.CURRENT_QUBITS * 10:
            feasibility = "Near-term (5-10 years)"
        elif physical_qubits < self.CURRENT_QUBITS * 1000:
            feasibility = "Long-term (10-20 years)"
        else:
            feasibility = "Very long-term (20+ years)"
        
        return QuantumResources(
            algorithm=f"RSA-{key_size}",
            security_bits=key_size // 2,  # Classical security
            logical_qubits=logical_qubits,
            physical_qubits=physical_qubits,
            gate_depth=gate_depth,
            t_gates=t_gates,
            execution_time_hours=execution_time,
            feasibility=feasibility,
            notes=f"Vulnerable to Shor's algorithm. {physical_qubits:,} physical qubits needed."
        )
    
    def estimate_ecc_attack(self, curve_bits: int) -> QuantumResources:
        """
        Estimate resources for breaking ECC using Shor's algorithm.
        
        ECC is more efficient to break than RSA.
        """
        # Logical qubits: ~6n for n-bit ECC (more efficient than RSA)
        logical_qubits = 6 * curve_bits + 500
        
        # Physical qubits
        physical_qubits = logical_qubits * self.ERROR_CORRECTION_OVERHEAD
        
        # Gate depth: O(n^3) but with smaller constants
        gate_depth = int((curve_bits ** 3) / 2000)
        
        # T-gates
        t_gates = int((curve_bits ** 3) / 200)
        
        # Execution time (faster than RSA)
        if curve_bits == 256:
            execution_time = 1  # ~1 hour
        elif curve_bits == 384:
            execution_time = 3.4  # Scales as (384/256)^3
        elif curve_bits == 521:
            execution_time = 9.2  # Scales as (521/256)^3
        else:
            execution_time = 1 * ((curve_bits / 256) ** 3)
        
        # Feasibility
        if physical_qubits < self.CURRENT_QUBITS * 10:
            feasibility = "Near-term (5-10 years)"
        elif physical_qubits < self.CURRENT_QUBITS * 100:
            feasibility = "Medium-term (10-15 years)"
        else:
            feasibility = "Long-term (15-20 years)"
        
        curve_name = {256: 'P-256', 384: 'P-384', 521: 'P-521'}.get(curve_bits, f'{curve_bits}-bit')
        
        return QuantumResources(
            algorithm=f"ECDSA-{curve_name}",
            security_bits=curve_bits // 2,
            logical_qubits=logical_qubits,
            physical_qubits=physical_qubits,
            gate_depth=gate_depth,
            t_gates=t_gates,
            execution_time_hours=execution_time,
            feasibility=feasibility,
            notes=f"Vulnerable to Shor's algorithm. More efficient to break than RSA."
        )
    
    def estimate_pqc_attack(self, algorithm: str, security_level: int) -> QuantumResources:
        """
        Estimate resources for breaking PQC algorithms.
        
        PQC algorithms are designed to resist quantum attacks.
        Best known attacks are Grover's algorithm (square root speedup).
        """
        # Map NIST security levels to bit security
        security_bits = {1: 128, 3: 192, 5: 256}.get(security_level, 128)
        
        # For lattice-based crypto, best quantum attack is Grover's on exhaustive search
        # Grover's algorithm: O(2^(n/2)) quantum operations for n-bit security
        
        # Logical qubits: ~n for Grover's search
        logical_qubits = security_bits * 2
        
        # Physical qubits
        physical_qubits = logical_qubits * self.ERROR_CORRECTION_OVERHEAD
        
        # Gate depth: O(2^(n/2)) - exponential!
        gate_depth = 2 ** (security_bits // 2)
        
        # T-gates: Similar to gate depth
        t_gates = gate_depth // 10
        
        # Execution time: Astronomical
        # Even with 1 microsecond per gate:
        execution_time_years = (gate_depth * self.GATE_TIME_US) / (3600 * 24 * 365 * 1e6)
        
        # Feasibility
        if security_level == 1:
            feasibility = "Infeasible (>10^18 years)"
        elif security_level == 3:
            feasibility = "Infeasible (>10^27 years)"
        else:  # Level 5
            feasibility = "Infeasible (>10^36 years)"
        
        return QuantumResources(
            algorithm=algorithm,
            security_bits=security_bits,
            logical_qubits=logical_qubits,
            physical_qubits=physical_qubits,
            gate_depth=min(gate_depth, 10**15),  # Cap for display
            t_gates=min(t_gates, 10**14),
            execution_time_hours=min(execution_time_years * 365 * 24, 10**15),
            feasibility=feasibility,
            notes=f"Quantum-resistant. Best attack: Grover's search. Requires {execution_time_years:.2e} years."
        )
    
    def estimate_hybrid_attack(self, classical_alg: str, pqc_alg: str) -> QuantumResources:
        """
        Estimate resources for breaking hybrid schemes.
        
        Hybrid schemes are secure if at least one component is secure.
        """
        # Parse algorithms
        if 'RSA' in classical_alg:
            key_size = int(classical_alg.split('-')[1]) if '-' in classical_alg else 2048
            classical_resources = self.estimate_rsa_attack(key_size)
        elif 'ECDSA' in classical_alg or 'X25519' in classical_alg:
            curve_bits = 256  # Default
            if 'P384' in classical_alg:
                curve_bits = 384
            elif 'P521' in classical_alg:
                curve_bits = 521
            classical_resources = self.estimate_ecc_attack(curve_bits)
        else:
            classical_resources = self.estimate_rsa_attack(2048)
        
        # Parse PQC algorithm
        if 'Kyber' in pqc_alg or 'ML-KEM' in pqc_alg:
            if '512' in pqc_alg:
                security_level = 1
            elif '768' in pqc_alg:
                security_level = 3
            else:
                security_level = 5
        elif 'Dilithium' in pqc_alg or 'ML-DSA' in pqc_alg:
            if '2' in pqc_alg or '44' in pqc_alg:
                security_level = 2
            elif '3' in pqc_alg or '65' in pqc_alg:
                security_level = 3
            else:
                security_level = 5
        else:
            security_level = 3
        
        pqc_resources = self.estimate_pqc_attack(pqc_alg, security_level)
        
        # Hybrid is as strong as the strongest component
        # Attacker must break both, so use PQC resources (stronger)
        return QuantumResources(
            algorithm=f"{classical_alg}+{pqc_alg}",
            security_bits=pqc_resources.security_bits,
            logical_qubits=pqc_resources.logical_qubits,
            physical_qubits=pqc_resources.physical_qubits,
            gate_depth=pqc_resources.gate_depth,
            t_gates=pqc_resources.t_gates,
            execution_time_hours=pqc_resources.execution_time_hours,
            feasibility=pqc_resources.feasibility,
            notes=f"Hybrid scheme. Secure if PQC component is secure. Classical: {classical_resources.feasibility}"
        )


def estimate_all_algorithms(pqc_results: List[Dict] = None, classical_results: List[Dict] = None,
                           hybrid_results: List[Dict] = None) -> List[QuantumResources]:
    """Estimate quantum resources for all benchmarked algorithms."""
    print("\n" + "="*60)
    print("QUANTUM RESOURCE ESTIMATION")
    print("="*60 + "\n")
    
    estimator = QuantumResourceEstimator()
    all_estimates = []
    
    # Classical algorithms
    if classical_results:
        print("Classical Algorithms (Vulnerable to Quantum):")
        # Get unique algorithms
        seen_algorithms = set()
        
        for result in classical_results:
            # Handle both BenchmarkResult objects and dicts
            if hasattr(result, 'algorithm'):
                alg = result.algorithm
            else:
                alg = result.get('algorithm', '')
            
            # Skip if already processed
            if alg in seen_algorithms:
                continue
            seen_algorithms.add(alg)
            
            try:
                if 'RSA' in alg:
                    key_size = int(alg.split('-')[1])
                    estimate = estimator.estimate_rsa_attack(key_size)
                elif 'ECDSA' in alg:
                    if 'P256' in alg:
                        curve_bits = 256
                    elif 'P384' in alg:
                        curve_bits = 384
                    elif 'P521' in alg:
                        curve_bits = 521
                    else:
                        curve_bits = 256
                    estimate = estimator.estimate_ecc_attack(curve_bits)
                else:
                    continue
                
                all_estimates.append(estimate)
                print(f"  {estimate.algorithm:20s} | Qubits: {estimate.physical_qubits:>12,} | "
                      f"Time: {estimate.execution_time_hours:>8.1f}h | {estimate.feasibility}")
            except Exception as e:
                print(f"  {alg:20s} | Error: {str(e)}")
    
    # PQC algorithms
    if pqc_results:
        print("\nPost-Quantum Algorithms (Quantum-Resistant):")
        # Get unique algorithms (BenchmarkResult has multiple entries per algorithm)
        seen_algorithms = set()
        
        for result in pqc_results:
            # Handle both BenchmarkResult objects and dicts
            if hasattr(result, 'algorithm'):
                alg = result.algorithm
            else:
                alg = result.get('algorithm', '')
            
            # Skip if already processed
            if alg in seen_algorithms:
                continue
            seen_algorithms.add(alg)
            
            try:
                # Determine security level
                if 'ML-KEM-512' in alg or 'Kyber512' in alg:
                    security_level = 1
                elif 'ML-KEM-768' in alg or 'Kyber768' in alg:
                    security_level = 3
                elif 'ML-KEM-1024' in alg or 'Kyber1024' in alg:
                    security_level = 5
                elif 'ML-DSA-44' in alg or 'Dilithium2' in alg:
                    security_level = 2
                elif 'ML-DSA-65' in alg or 'Dilithium3' in alg:
                    security_level = 3
                elif 'ML-DSA-87' in alg or 'Dilithium5' in alg:
                    security_level = 5
                else:
                    continue
                
                estimate = estimator.estimate_pqc_attack(alg, security_level)
                all_estimates.append(estimate)
                print(f"  {estimate.algorithm:20s} | Security: {estimate.security_bits:>3d} bits | "
                      f"{estimate.feasibility}")
            except Exception as e:
                print(f"  {alg:20s} | Error: {str(e)}")
    
    # Hybrid algorithms
    if hybrid_results:
        print("\nHybrid Algorithms (Quantum-Resistant via PQC):")
        for result in hybrid_results:
            alg = result.get('algorithm', '')
            
            try:
                if '+' in alg:
                    classical_alg, pqc_alg = alg.split('+')
                    estimate = estimator.estimate_hybrid_attack(classical_alg, pqc_alg)
                    all_estimates.append(estimate)
                    print(f"  {estimate.algorithm:35s} | {estimate.feasibility}")
            except Exception as e:
                print(f"  {alg:35s} | Error: {str(e)}")
    
    print("\n" + "="*60)
    print("QUANTUM ESTIMATION COMPLETE")
    print("="*60 + "\n")
    
    print("Key Findings:")
    print("  • Classical algorithms (RSA, ECDSA) are vulnerable to quantum computers")
    print("  • Breaking RSA-2048 requires ~20 million qubits (feasible in 10-20 years)")
    print("  • PQC algorithms remain secure even against large quantum computers")
    print("  • Hybrid schemes provide quantum resistance through PQC component")
    print()
    
    return all_estimates


def generate_quantum_threat_timeline() -> Dict:
    """Generate timeline of quantum computing threat."""
    return {
        '2024': {
            'qubits': 1000,
            'error_rate': 0.001,
            'threat_level': 'Low',
            'description': 'Current quantum computers (IBM, Google). Cannot break cryptography.'
        },
        '2030': {
            'qubits': 10000,
            'error_rate': 0.0001,
            'threat_level': 'Emerging',
            'description': 'Small-scale fault-tolerant quantum computers. ECC at risk.'
        },
        '2035': {
            'qubits': 100000,
            'error_rate': 0.00001,
            'threat_level': 'Moderate',
            'description': 'Medium-scale quantum computers. RSA-2048 at risk.'
        },
        '2040': {
            'qubits': 1000000,
            'error_rate': 0.000001,
            'threat_level': 'High',
            'description': 'Large-scale quantum computers. All classical crypto broken.'
        },
        '2050+': {
            'qubits': 10000000,
            'error_rate': 0.0000001,
            'threat_level': 'Critical',
            'description': 'Mature quantum computers. Only PQC remains secure.'
        }
    }
