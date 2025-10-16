"""
Network Performance Simulation
Simulate TLS handshake and network overhead for different cryptographic algorithms.
"""

import time
import statistics
from typing import Dict, List, Tuple
from dataclasses import dataclass


@dataclass
class NetworkCondition:
    """Network condition parameters."""
    name: str
    latency_ms: float  # One-way latency
    bandwidth_mbps: float
    packet_loss: float  # Percentage


# Common network conditions
NETWORK_CONDITIONS = {
    'LAN': NetworkCondition('LAN', 0.5, 1000, 0.0),
    '5G': NetworkCondition('5G', 10, 100, 0.1),
    '4G': NetworkCondition('4G', 30, 20, 0.5),
    '3G': NetworkCondition('3G', 100, 2, 2.0),
    'Satellite': NetworkCondition('Satellite', 250, 10, 1.0),
}


class NetworkSimulator:
    """Simulate network performance for cryptographic operations."""
    
    def __init__(self, iterations: int = 100):
        self.iterations = iterations
    
    def simulate_tls_handshake(self, algorithm_data: Dict, network: NetworkCondition) -> Dict:
        """
        Simulate TLS 1.3 handshake with given algorithm.
        
        TLS 1.3 Handshake (1-RTT):
        1. ClientHello (includes key share)
        2. ServerHello + EncryptedExtensions + Certificate + CertificateVerify + Finished
        3. Client: Finished
        
        Args:
            algorithm_data: Dict with keygen, encap/sign, decap/verify times and sizes
            network: Network condition parameters
        """
        # Extract algorithm performance data
        # Handle both BenchmarkResult format and hybrid format
        algorithm_name = algorithm_data.get('algorithm', 'Unknown')
        
        # Check if this is a BenchmarkResult converted to dict
        if 'operation' in algorithm_data:
            # BenchmarkResult format - operation field contains the operation type
            operation_type = algorithm_data.get('operation', '')
            keygen_us = algorithm_data.get('median_us', 0) if 'keygen' in operation_type.lower() else 0
            
            # For BenchmarkResult, we need to estimate based on operation type
            if 'encap' in operation_type.lower() or 'decap' in operation_type.lower():
                handshake_type = 'KEM'
                operation1_us = algorithm_data.get('median_us', 0)
                operation2_us = algorithm_data.get('median_us', 0)
                pk_size = 1184  # Default Kyber768 size
                ct_size = 1088
            elif 'sign' in operation_type.lower() or 'verify' in operation_type.lower():
                handshake_type = 'Signature'
                operation1_us = algorithm_data.get('median_us', 0)
                operation2_us = algorithm_data.get('median_us', 0)
                pk_size = 1952  # Default Dilithium3 size
                ct_size = 3293
            else:
                # Default to KEM
                handshake_type = 'KEM'
                operation1_us = algorithm_data.get('median_us', 0)
                operation2_us = algorithm_data.get('median_us', 0)
                pk_size = 1184
                ct_size = 1088
        else:
            # Hybrid/Classical format with explicit fields
            keygen_us = algorithm_data.get('keygen_median_us', 0)
            
            # Determine if KEM or Signature
            if 'encap_median_us' in algorithm_data:
                # KEM algorithm
                operation1_us = algorithm_data['encap_median_us']
                operation2_us = algorithm_data['decap_median_us']
                pk_size = algorithm_data.get('public_key_size', 0)
                ct_size = algorithm_data.get('ciphertext_size', 0)
                handshake_type = 'KEM'
            else:
                # Signature algorithm
                operation1_us = algorithm_data.get('sign_median_us', 0)
                operation2_us = algorithm_data.get('verify_median_us', 0)
                pk_size = algorithm_data.get('public_key_size', 0)
                sig_size = algorithm_data.get('signature_size', 0)
                ct_size = sig_size
                handshake_type = 'Signature'
        
        # Simulate handshake components
        results = []
        
        for _ in range(self.iterations):
            # Client: Generate ephemeral key + create ClientHello
            client_keygen = keygen_us / 1000  # Convert to ms
            client_hello_size = 200 + pk_size  # Base TLS overhead + public key
            
            # Network: Send ClientHello
            rtt1_send = self._simulate_transmission(client_hello_size, network)
            
            # Server: Process ClientHello, generate key, sign, create response
            server_keygen = keygen_us / 1000
            server_operation = operation1_us / 1000  # Sign or encap
            server_hello_size = 4000 + pk_size + ct_size  # Certificate + signature/ciphertext
            
            # Network: Send ServerHello + Certificate + Finished
            rtt1_recv = self._simulate_transmission(server_hello_size, network)
            
            # Client: Verify signature or decap, derive keys, send Finished
            client_operation = operation2_us / 1000  # Verify or decap
            client_finished_size = 100  # Finished message
            
            # Network: Send Finished
            rtt2_send = self._simulate_transmission(client_finished_size, network)
            
            # Total handshake time
            total_time = (
                client_keygen +
                rtt1_send +
                server_keygen +
                server_operation +
                rtt1_recv +
                client_operation +
                rtt2_send
            )
            
            results.append(total_time)
        
        # Calculate statistics
        median_time = statistics.median(results)
        mean_time = statistics.mean(results)
        min_time = min(results)
        max_time = max(results)
        
        # Calculate bandwidth usage
        total_bytes = client_hello_size + server_hello_size + client_finished_size
        
        return {
            'algorithm': algorithm_data.get('algorithm', 'Unknown'),
            'network': network.name,
            'handshake_type': handshake_type,
            'median_ms': median_time,
            'mean_ms': mean_time,
            'min_ms': min_time,
            'max_ms': max_time,
            'total_bytes': total_bytes,
            'bandwidth_kb': total_bytes / 1024,
            'network_latency_ms': network.latency_ms * 2,  # RTT
            'crypto_time_ms': (keygen_us * 2 + operation1_us + operation2_us) / 1000,
            'network_time_ms': median_time - (keygen_us * 2 + operation1_us + operation2_us) / 1000
        }
    
    def _simulate_transmission(self, size_bytes: int, network: NetworkCondition) -> float:
        """
        Simulate network transmission time.
        
        Returns:
            Time in milliseconds
        """
        # Transmission time = latency + (size / bandwidth)
        transmission_time_ms = (size_bytes * 8) / (network.bandwidth_mbps * 1000)  # Convert to ms
        total_time = network.latency_ms + transmission_time_ms
        
        # Add packet loss penalty (retransmission)
        if network.packet_loss > 0:
            # Simplified: add percentage of time for retransmissions
            total_time *= (1 + network.packet_loss / 100)
        
        return total_time
    
    def simulate_bulk_data_transfer(self, algorithm_data: Dict, network: NetworkCondition, 
                                   data_size_mb: float = 10) -> Dict:
        """
        Simulate bulk data transfer with encryption/decryption.
        
        Args:
            algorithm_data: Algorithm performance data
            network: Network condition
            data_size_mb: Size of data to transfer in MB
        """
        # Assume symmetric encryption after handshake (AES-256-GCM)
        # AES-256-GCM: ~1-2 GB/s on modern CPUs
        aes_throughput_mbps = 1000  # MB/s
        
        data_size_bytes = data_size_mb * 1024 * 1024
        
        # Encryption time
        encryption_time_ms = (data_size_bytes / (aes_throughput_mbps * 1024)) * 1000
        
        # Network transmission time
        network_time_ms = (data_size_bytes * 8) / (network.bandwidth_mbps * 1000)
        
        # Decryption time
        decryption_time_ms = encryption_time_ms
        
        # Total time
        total_time_ms = encryption_time_ms + network_time_ms + decryption_time_ms
        
        # Add handshake overhead
        handshake_result = self.simulate_tls_handshake(algorithm_data, network)
        total_with_handshake = total_time_ms + handshake_result['median_ms']
        
        return {
            'algorithm': algorithm_data.get('algorithm', 'Unknown'),
            'network': network.name,
            'data_size_mb': data_size_mb,
            'handshake_ms': handshake_result['median_ms'],
            'encryption_ms': encryption_time_ms,
            'network_ms': network_time_ms,
            'decryption_ms': decryption_time_ms,
            'total_ms': total_time_ms,
            'total_with_handshake_ms': total_with_handshake,
            'throughput_mbps': (data_size_mb * 8) / (total_with_handshake / 1000)
        }
    
    def compare_handshake_overhead(self, algorithms: List[Dict], network: NetworkCondition) -> List[Dict]:
        """Compare TLS handshake overhead across multiple algorithms."""
        results = []
        
        for alg_data in algorithms:
            result = self.simulate_tls_handshake(alg_data, network)
            results.append(result)
        
        return results


def benchmark_network_performance(pqc_results: List[Dict], classical_results: List[Dict] = None,
                                 hybrid_results: List[Dict] = None, iterations: int = 100) -> List[Dict]:
    """
    Benchmark network performance for all algorithms across different network conditions.
    
    Args:
        pqc_results: PQC benchmark results
        classical_results: Classical benchmark results (optional)
        hybrid_results: Hybrid benchmark results (optional)
        iterations: Number of simulation iterations
    """
    print("\n" + "="*60)
    print("NETWORK PERFORMANCE SIMULATION")
    print("="*60 + "\n")
    
    simulator = NetworkSimulator(iterations)
    all_results = []
    
    # Combine all algorithm results
    all_algorithms = pqc_results.copy()
    if classical_results:
        all_algorithms.extend(classical_results)
    if hybrid_results:
        all_algorithms.extend(hybrid_results)
    
    # Simulate for each network condition
    for net_name, network in NETWORK_CONDITIONS.items():
        print(f"\nSimulating {net_name} ({network.latency_ms}ms latency, {network.bandwidth_mbps}Mbps):")
        
        for alg_data in all_algorithms:
            try:
                result = simulator.simulate_tls_handshake(alg_data, network)
                all_results.append(result)
                
                # Get algorithm name safely
                alg_name = alg_data.get('algorithm', 'Unknown') if isinstance(alg_data, dict) else str(alg_data)
                
                print(f"  {alg_name:30s} | "
                      f"Handshake: {result['median_ms']:7.2f}ms | "
                      f"Bandwidth: {result['bandwidth_kb']:6.2f}KB")
            except Exception as e:
                # Get algorithm name safely for error message
                alg_name = alg_data.get('algorithm', 'Unknown') if isinstance(alg_data, dict) else str(alg_data)
                print(f"  {alg_name:30s} | Error: {str(e)}")
    
    print("\n" + "="*60)
    print("NETWORK SIMULATION COMPLETE")
    print("="*60 + "\n")
    
    return all_results


def analyze_network_bottlenecks(network_results: List[Dict]) -> Dict:
    """
    Analyze where bottlenecks occur (crypto vs network).
    
    Returns:
        Analysis summary with recommendations
    """
    analysis = {
        'crypto_bound': [],
        'network_bound': [],
        'balanced': []
    }
    
    for result in network_results:
        crypto_ratio = result['crypto_time_ms'] / result['median_ms']
        
        if crypto_ratio > 0.6:
            analysis['crypto_bound'].append(result)
        elif crypto_ratio < 0.3:
            analysis['network_bound'].append(result)
        else:
            analysis['balanced'].append(result)
    
    return analysis
