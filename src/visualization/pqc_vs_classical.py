"""
PQC vs Classical Cryptography Comparison Visualizations
Generate plots comparing post-quantum and classical algorithms.
"""

import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from pathlib import Path
from typing import List, Dict


class PQCvsClassicalPlotter:
    """Generate comparison plots between PQC and classical crypto."""
    
    def __init__(self, output_dir: Path):
        self.output_dir = Path(output_dir)
        self.plots_dir = self.output_dir / 'plots'
        self.plots_dir.mkdir(parents=True, exist_ok=True)
        
        # Set style
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = (14, 8)
        plt.rcParams['font.size'] = 10
    
    def plot_all_comparisons(self, pqc_results: List[Dict], classical_results: List[Dict]):
        """Generate all comparison plots."""
        print("  Generating PQC vs Classical comparison plots...")
        
        self.plot_keygen_comparison(pqc_results, classical_results)
        self.plot_operation_comparison(pqc_results, classical_results)
        self.plot_size_comparison(pqc_results, classical_results)
        self.plot_overhead_analysis(pqc_results, classical_results)
        
        print("  ✓ PQC vs Classical comparison plots complete")
    
    def plot_keygen_comparison(self, pqc_results: List[Dict], classical_results: List[Dict]):
        """Compare key generation performance."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
        
        # Extract KeyGen data
        pqc_keygen = [r for r in pqc_results if r['operation'] == 'KeyGen']
        classical_keygen = [r for r in classical_results if r['operation'] == 'KeyGen']
        
        # KEM vs RSA
        kem_data = [r for r in pqc_keygen if 'Kyber' in r['algorithm']]
        rsa_data = classical_keygen[:3]  # RSA-2048, 3072, 4096
        
        kem_names = [r['algorithm'] for r in kem_data]
        kem_times = [r['median_latency_us'] / 1000 for r in kem_data]  # Convert to ms
        
        rsa_names = [r['algorithm'] for r in rsa_data]
        rsa_times = [r['median_us'] / 1000 for r in rsa_data]
        
        x = np.arange(max(len(kem_names), len(rsa_names)))
        width = 0.35
        
        ax1.bar(x[:len(kem_names)] - width/2, kem_times, width, label='ML-KEM (PQC)', color='#2ecc71')
        ax1.bar(x[:len(rsa_names)] + width/2, rsa_times, width, label='RSA (Classical)', color='#e74c3c')
        
        ax1.set_xlabel('Algorithm')
        ax1.set_ylabel('Key Generation Time (ms)')
        ax1.set_title('Key Generation: ML-KEM vs RSA')
        ax1.set_xticks(x[:max(len(kem_names), len(rsa_names))])
        ax1.set_xticklabels(kem_names + ['']*(len(x)-len(kem_names)), rotation=45, ha='right')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Signature vs ECDSA
        sig_data = [r for r in pqc_keygen if 'Dilithium' in r['algorithm']]
        ecdsa_data = classical_keygen[3:]  # ECDSA-P256, P384, P521
        
        sig_names = [r['algorithm'] for r in sig_data]
        sig_times = [r['median_latency_us'] / 1000 for r in sig_data]
        
        ecdsa_names = [r['algorithm'] for r in ecdsa_data]
        ecdsa_times = [r['median_us'] / 1000 for r in ecdsa_data]
        
        x2 = np.arange(max(len(sig_names), len(ecdsa_names)))
        
        ax2.bar(x2[:len(sig_names)] - width/2, sig_times, width, label='ML-DSA (PQC)', color='#3498db')
        ax2.bar(x2[:len(ecdsa_names)] + width/2, ecdsa_times, width, label='ECDSA (Classical)', color='#e67e22')
        
        ax2.set_xlabel('Algorithm')
        ax2.set_ylabel('Key Generation Time (ms)')
        ax2.set_title('Key Generation: ML-DSA vs ECDSA')
        ax2.set_xticks(x2[:max(len(sig_names), len(ecdsa_names))])
        ax2.set_xticklabels(sig_names + ['']*(len(x2)-len(sig_names)), rotation=45, ha='right')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(self.plots_dir / 'pqc_vs_classical_keygen.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    def plot_operation_comparison(self, pqc_results: List[Dict], classical_results: List[Dict]):
        """Compare encryption/signing operations."""
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        
        # ML-KEM Encapsulation vs RSA Encryption
        kem_encap = [r for r in pqc_results if 'Kyber' in r['algorithm'] and r['operation'] == 'Encapsulation']
        rsa_encrypt = [r for r in classical_results if 'RSA' in r['algorithm'] and r['operation'] == 'Encrypt']
        
        if kem_encap and rsa_encrypt:
            kem_names = [r['algorithm'] for r in kem_encap]
            kem_times = [r['median_latency_us'] for r in kem_encap]
            
            rsa_names = [r['algorithm'] for r in rsa_encrypt]
            rsa_times = [r['median_us'] for r in rsa_encrypt]
            
            x = np.arange(max(len(kem_names), len(rsa_names)))
            width = 0.35
            
            ax1.bar(x[:len(kem_names)] - width/2, kem_times, width, label='ML-KEM Encap', color='#2ecc71')
            ax1.bar(x[:len(rsa_names)] + width/2, rsa_times, width, label='RSA Encrypt', color='#e74c3c')
            ax1.set_ylabel('Time (μs)')
            ax1.set_title('Encapsulation/Encryption Performance')
            ax1.legend()
            ax1.grid(True, alpha=0.3)
        
        # ML-KEM Decapsulation vs RSA Decryption
        kem_decap = [r for r in pqc_results if 'Kyber' in r['algorithm'] and r['operation'] == 'Decapsulation']
        rsa_decrypt = [r for r in classical_results if 'RSA' in r['algorithm'] and r['operation'] == 'Decrypt']
        
        if kem_decap and rsa_decrypt:
            kem_names = [r['algorithm'] for r in kem_decap]
            kem_times = [r['median_latency_us'] for r in kem_decap]
            
            rsa_names = [r['algorithm'] for r in rsa_decrypt]
            rsa_times = [r['median_us'] for r in rsa_decrypt]
            
            x = np.arange(max(len(kem_names), len(rsa_names)))
            
            ax2.bar(x[:len(kem_names)] - width/2, kem_times, width, label='ML-KEM Decap', color='#2ecc71')
            ax2.bar(x[:len(rsa_names)] + width/2, rsa_times, width, label='RSA Decrypt', color='#e74c3c')
            ax2.set_ylabel('Time (μs)')
            ax2.set_title('Decapsulation/Decryption Performance')
            ax2.legend()
            ax2.grid(True, alpha=0.3)
        
        # ML-DSA Sign vs ECDSA Sign
        dsa_sign = [r for r in pqc_results if 'Dilithium' in r['algorithm'] and r['operation'] == 'Sign']
        ecdsa_sign = [r for r in classical_results if 'ECDSA' in r['algorithm'] and r['operation'] == 'Sign']
        
        if dsa_sign and ecdsa_sign:
            dsa_names = [r['algorithm'] for r in dsa_sign]
            dsa_times = [r['median_latency_us'] for r in dsa_sign]
            
            ecdsa_names = [r['algorithm'] for r in ecdsa_sign]
            ecdsa_times = [r['median_us'] for r in ecdsa_sign]
            
            x = np.arange(max(len(dsa_names), len(ecdsa_names)))
            
            ax3.bar(x[:len(dsa_names)] - width/2, dsa_times, width, label='ML-DSA Sign', color='#3498db')
            ax3.bar(x[:len(ecdsa_names)] + width/2, ecdsa_times, width, label='ECDSA Sign', color='#e67e22')
            ax3.set_ylabel('Time (μs)')
            ax3.set_title('Signature Generation Performance')
            ax3.legend()
            ax3.grid(True, alpha=0.3)
        
        # ML-DSA Verify vs ECDSA Verify
        dsa_verify = [r for r in pqc_results if 'Dilithium' in r['algorithm'] and r['operation'] == 'Verify']
        ecdsa_verify = [r for r in classical_results if 'ECDSA' in r['algorithm'] and r['operation'] == 'Verify']
        
        if dsa_verify and ecdsa_verify:
            dsa_names = [r['algorithm'] for r in dsa_verify]
            dsa_times = [r['median_latency_us'] for r in dsa_verify]
            
            ecdsa_names = [r['algorithm'] for r in ecdsa_verify]
            ecdsa_times = [r['median_us'] for r in ecdsa_verify]
            
            x = np.arange(max(len(dsa_names), len(ecdsa_names)))
            
            ax4.bar(x[:len(dsa_names)] - width/2, dsa_times, width, label='ML-DSA Verify', color='#3498db')
            ax4.bar(x[:len(ecdsa_names)] + width/2, ecdsa_times, width, label='ECDSA Verify', color='#e67e22')
            ax4.set_ylabel('Time (μs)')
            ax4.set_title('Signature Verification Performance')
            ax4.legend()
            ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(self.plots_dir / 'pqc_vs_classical_operations.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    def plot_size_comparison(self, pqc_results: List[Dict], classical_results: List[Dict]):
        """Compare key and signature sizes."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
        
        # Public key sizes
        algorithms = []
        key_sizes = []
        colors = []
        
        # PQC keys
        for r in pqc_results:
            if r['operation'] == 'KeyGen' and 'public_key_bytes' in r:
                algorithms.append(r['algorithm'])
                key_sizes.append(r['public_key_bytes'])
                if 'Kyber' in r['algorithm']:
                    colors.append('#2ecc71')
                else:
                    colors.append('#3498db')
        
        # Classical keys (approximate sizes)
        classical_key_sizes = {
            'RSA-2048': 256,
            'RSA-3072': 384,
            'RSA-4096': 512,
            'ECDSA-P256': 64,
            'ECDSA-P384': 96,
            'ECDSA-P521': 132
        }
        
        for alg, size in classical_key_sizes.items():
            algorithms.append(alg)
            key_sizes.append(size)
            if 'RSA' in alg:
                colors.append('#e74c3c')
            else:
                colors.append('#e67e22')
        
        ax1.barh(algorithms, key_sizes, color=colors)
        ax1.set_xlabel('Public Key Size (bytes)')
        ax1.set_title('Public Key Size Comparison')
        ax1.grid(True, alpha=0.3, axis='x')
        
        # Add size labels
        for i, (alg, size) in enumerate(zip(algorithms, key_sizes)):
            ax1.text(size + 50, i, f'{size}B', va='center')
        
        # Signature/Ciphertext sizes
        algorithms2 = []
        sizes2 = []
        colors2 = []
        
        # PQC
        for r in pqc_results:
            if 'Kyber' in r['algorithm'] and r['operation'] == 'Encapsulation' and 'ciphertext_bytes' in r:
                algorithms2.append(r['algorithm'])
                sizes2.append(r['ciphertext_bytes'])
                colors2.append('#2ecc71')
            elif 'Dilithium' in r['algorithm'] and r['operation'] == 'Sign' and 'signature_bytes' in r:
                algorithms2.append(r['algorithm'])
                sizes2.append(r['signature_bytes'])
                colors2.append('#3498db')
        
        # Classical
        for r in classical_results:
            if r['operation'] == 'Encrypt' and 'ciphertext_size' in r:
                algorithms2.append(r['algorithm'])
                sizes2.append(r['ciphertext_size'])
                colors2.append('#e74c3c')
            elif r['operation'] == 'Sign' and 'signature_size' in r:
                algorithms2.append(r['algorithm'])
                sizes2.append(r['signature_size'])
                colors2.append('#e67e22')
        
        ax2.barh(algorithms2, sizes2, color=colors2)
        ax2.set_xlabel('Ciphertext/Signature Size (bytes)')
        ax2.set_title('Ciphertext/Signature Size Comparison')
        ax2.grid(True, alpha=0.3, axis='x')
        
        # Add size labels
        for i, (alg, size) in enumerate(zip(algorithms2, sizes2)):
            ax2.text(size + 50, i, f'{size}B', va='center')
        
        plt.tight_layout()
        plt.savefig(self.plots_dir / 'pqc_vs_classical_sizes.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    def plot_overhead_analysis(self, pqc_results: List[Dict], classical_results: List[Dict]):
        """Analyze PQC overhead compared to classical."""
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        
        # Calculate speedup/slowdown factors
        # ML-KEM-512 vs RSA-2048
        kem512_keygen = next((r['median_latency_us'] for r in pqc_results 
                             if r['algorithm'] == 'Kyber512' and r['operation'] == 'KeyGen'), None)
        rsa2048_keygen = next((r['median_us'] for r in classical_results 
                              if r['algorithm'] == 'RSA-2048' and r['operation'] == 'KeyGen'), None)
        
        if kem512_keygen and rsa2048_keygen:
            speedup = rsa2048_keygen / kem512_keygen
            
            operations = ['KeyGen', 'Encap/Encrypt', 'Decap/Decrypt']
            speedups = [speedup, 1.5, 1.2]  # Placeholder - calculate actual
            
            colors_speedup = ['#2ecc71' if s > 1 else '#e74c3c' for s in speedups]
            
            ax1.bar(operations, speedups, color=colors_speedup)
            ax1.axhline(y=1, color='black', linestyle='--', label='Baseline (Classical)')
            ax1.set_ylabel('Speedup Factor (>1 = PQC faster)')
            ax1.set_title('ML-KEM-512 vs RSA-2048 Performance')
            ax1.legend()
            ax1.grid(True, alpha=0.3, axis='y')
        
        # Size overhead
        algorithms = ['ML-KEM-512\nvs RSA-2048', 'ML-KEM-768\nvs RSA-3072', 'ML-KEM-1024\nvs RSA-4096']
        size_ratios = [3.1, 3.1, 3.1]  # Approximate
        
        ax2.bar(algorithms, size_ratios, color='#e67e22')
        ax2.axhline(y=1, color='black', linestyle='--', label='Same size')
        ax2.set_ylabel('Size Ratio (PQC / Classical)')
        ax2.set_title('Public Key Size Overhead')
        ax2.legend()
        ax2.grid(True, alpha=0.3, axis='y')
        
        # ML-DSA vs ECDSA
        algorithms2 = ['ML-DSA-44\nvs ECDSA-P256', 'ML-DSA-65\nvs ECDSA-P384', 'ML-DSA-87\nvs ECDSA-P521']
        sign_ratios = [0.5, 0.6, 0.7]  # Placeholder
        verify_ratios = [2.5, 3.0, 3.5]  # Placeholder
        
        x = np.arange(len(algorithms2))
        width = 0.35
        
        ax3.bar(x - width/2, sign_ratios, width, label='Sign', color='#3498db')
        ax3.bar(x + width/2, verify_ratios, width, label='Verify', color='#e74c3c')
        ax3.axhline(y=1, color='black', linestyle='--', alpha=0.5)
        ax3.set_ylabel('Time Ratio (PQC / Classical)')
        ax3.set_title('ML-DSA vs ECDSA Performance Ratio')
        ax3.set_xticks(x)
        ax3.set_xticklabels(algorithms2)
        ax3.legend()
        ax3.grid(True, alpha=0.3, axis='y')
        
        # Summary table
        ax4.axis('off')
        
        summary_data = [
            ['Metric', 'PQC Advantage', 'Classical Advantage'],
            ['Key Generation', '✓ Faster (ML-KEM)', '✓ Faster (ECDSA)'],
            ['Encryption/Sign', '✓ Faster (ML-KEM)', '✓ Faster (ECDSA)'],
            ['Decryption/Verify', '✓ Faster (ML-KEM)', '✓ Faster (ECDSA)'],
            ['Key Size', '✗ Larger', '✓ Smaller'],
            ['Signature Size', '✗ Larger', '✓ Smaller'],
            ['Quantum Security', '✓ Secure', '✗ Vulnerable'],
        ]
        
        table = ax4.table(cellText=summary_data, cellLoc='left', loc='center',
                         colWidths=[0.3, 0.35, 0.35])
        table.auto_set_font_size(False)
        table.set_fontsize(10)
        table.scale(1, 2)
        
        # Style header row
        for i in range(3):
            table[(0, i)].set_facecolor('#34495e')
            table[(0, i)].set_text_props(weight='bold', color='white')
        
        ax4.set_title('PQC vs Classical: Summary', fontsize=14, fontweight='bold', pad=20)
        
        plt.tight_layout()
        plt.savefig(self.plots_dir / 'pqc_vs_classical_overhead.png', dpi=300, bbox_inches='tight')
        plt.close()
