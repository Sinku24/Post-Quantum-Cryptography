"""
Advanced visualization module for PQC benchmark results.
Includes comparative analysis, statistical visualizations, and interactive plots.
"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from pathlib import Path
from typing import List, Dict, Tuple
import sys
sys.path.append(str(Path(__file__).parent.parent))
from benchmarks.utils import BenchmarkResult

# Set publication-quality style
sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams['figure.figsize'] = (14, 8)
plt.rcParams['font.size'] = 11
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['axes.titlesize'] = 14


class AdvancedPlotter:
    """Generate advanced analytical plots from benchmark results."""
    
    def __init__(self, output_dir: Path):
        """Initialize advanced plotter."""
        self.output_dir = Path(output_dir)
        self.plots_dir = self.output_dir / "plots"
        self.plots_dir.mkdir(parents=True, exist_ok=True)
    
    def plot_kem_vs_dsa_comparison(self, results: List[BenchmarkResult], 
                                    filename: str = "kem_vs_dsa_comparison.png"):
        """Side-by-side comparison of KEM and DSA latencies."""
        fig, axes = plt.subplots(1, 3, figsize=(18, 6))
        
        # Prepare data
        kem_data = [r for r in results if 'ML-KEM' in r.algorithm]
        dsa_data = [r for r in results if 'ML-DSA' in r.algorithm]
        
        operations = ['KeyGen', 'Encapsulation', 'Decapsulation']
        dsa_operations = ['KeyGen', 'Sign', 'Verify']
        
        for idx, (kem_op, dsa_op) in enumerate(zip(operations, dsa_operations)):
            ax = axes[idx]
            
            # KEM data
            kem_filtered = [r for r in kem_data if r.operation == kem_op]
            kem_algs = [r.algorithm for r in kem_filtered]
            kem_latencies = [r.median_us for r in kem_filtered]
            
            # DSA data
            dsa_filtered = [r for r in dsa_data if r.operation == dsa_op]
            dsa_algs = [r.algorithm for r in dsa_filtered]
            dsa_latencies = [r.median_us for r in dsa_filtered]
            
            x = np.arange(max(len(kem_algs), len(dsa_algs)))
            width = 0.35
            
            # Plot bars
            if kem_filtered:
                ax.bar(x[:len(kem_algs)] - width/2, kem_latencies, width, 
                      label='ML-KEM', color='steelblue', alpha=0.8)
            if dsa_filtered:
                ax.bar(x[:len(dsa_algs)] + width/2, dsa_latencies, width, 
                      label='ML-DSA', color='coral', alpha=0.8)
            
            ax.set_ylabel('Latency (μs)')
            ax.set_title(f'{kem_op} vs {dsa_op}')
            ax.set_xticks(x)
            ax.set_xticklabels([f'Level {i+1}' for i in x], rotation=0)
            ax.legend()
            ax.grid(axis='y', alpha=0.3)
        
        plt.suptitle('ML-KEM vs ML-DSA Performance Comparison', fontsize=16, y=1.02)
        plt.tight_layout()
        plt.savefig(self.plots_dir / filename, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"✓ Saved: {filename}")
    
    def plot_security_level_comparison(self, results: List[BenchmarkResult],
                                       filename: str = "security_level_comparison.png"):
        """Compare performance across NIST security levels (1, 3, 5)."""
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # Map algorithms to security levels
        security_levels = {
            'ML-KEM-512': 1, 'ML-KEM-768': 3, 'ML-KEM-1024': 5,
            'ML-DSA-44': 2, 'ML-DSA-65': 3, 'ML-DSA-87': 5
        }
        
        # Prepare data with security levels
        data = []
        for r in results:
            level = security_levels.get(r.algorithm, 0)
            data.append({
                'Algorithm': r.algorithm,
                'Security Level': level,
                'Operation': r.operation,
                'Latency (μs)': r.median_us,
                'Throughput (ops/s)': r.ops_per_sec,
                'Memory (KB)': r.memory_kb,
                'Type': 'KEM' if 'KEM' in r.algorithm else 'DSA'
            })
        
        df = pd.DataFrame(data)
        
        # Plot 1: Latency by security level
        ax = axes[0, 0]
        for op in df['Operation'].unique():
            op_data = df[df['Operation'] == op]
            for alg_type in ['KEM', 'DSA']:
                type_data = op_data[op_data['Type'] == alg_type]
                if not type_data.empty:
                    ax.plot(type_data['Security Level'], type_data['Latency (μs)'], 
                           marker='o', label=f'{alg_type}-{op}', linewidth=2)
        ax.set_xlabel('NIST Security Level')
        ax.set_ylabel('Latency (μs)')
        ax.set_title('Latency vs Security Level')
        ax.legend(fontsize=8, ncol=2)
        ax.grid(True, alpha=0.3)
        
        # Plot 2: Throughput by security level
        ax = axes[0, 1]
        kem_keygen = df[(df['Type'] == 'KEM') & (df['Operation'] == 'KeyGen')]
        dsa_keygen = df[(df['Type'] == 'DSA') & (df['Operation'] == 'KeyGen')]
        ax.plot(kem_keygen['Security Level'], kem_keygen['Throughput (ops/s)'], 
               marker='s', label='KEM KeyGen', linewidth=2, color='steelblue')
        ax.plot(dsa_keygen['Security Level'], dsa_keygen['Throughput (ops/s)'], 
               marker='s', label='DSA KeyGen', linewidth=2, color='coral')
        ax.set_xlabel('NIST Security Level')
        ax.set_ylabel('Throughput (ops/s)')
        ax.set_title('KeyGen Throughput vs Security Level')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # Plot 3: Memory usage by security level
        ax = axes[1, 0]
        for alg_type in ['KEM', 'DSA']:
            type_data = df[(df['Type'] == alg_type) & (df['Operation'] == 'KeyGen')]
            if not type_data.empty:
                ax.plot(type_data['Security Level'], type_data['Memory (KB)'], 
                       marker='D', label=f'{alg_type}', linewidth=2, markersize=8)
        ax.set_xlabel('NIST Security Level')
        ax.set_ylabel('Memory Usage (KB)')
        ax.set_title('Memory Usage vs Security Level')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # Plot 4: Trade-off scatter (Latency vs Memory)
        ax = axes[1, 1]
        for alg_type, color in [('KEM', 'steelblue'), ('DSA', 'coral')]:
            type_data = df[(df['Type'] == alg_type) & (df['Operation'] == 'KeyGen')]
            if not type_data.empty:
                scatter = ax.scatter(type_data['Latency (μs)'], type_data['Memory (KB)'], 
                                    s=type_data['Security Level']*100, alpha=0.6, 
                                    c=color, label=alg_type, edgecolors='black', linewidth=1)
        ax.set_xlabel('Latency (μs)')
        ax.set_ylabel('Memory Usage (KB)')
        ax.set_title('Performance Trade-off (KeyGen)\nBubble size = Security Level')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        plt.suptitle('Security Level Performance Analysis', fontsize=16, y=0.995)
        plt.tight_layout()
        plt.savefig(self.plots_dir / filename, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"✓ Saved: {filename}")
    
    def plot_memory_heatmap(self, results: List[BenchmarkResult],
                           filename: str = "memory_heatmap.png"):
        """Generate memory usage heatmap."""
        # Prepare data
        data = []
        for r in results:
            data.append({
                'Algorithm': r.algorithm,
                'Operation': r.operation,
                'Memory (KB)': r.memory_kb
            })
        
        df = pd.DataFrame(data)
        pivot = df.pivot(index='Algorithm', columns='Operation', values='Memory (KB)')
        
        fig, ax = plt.subplots(figsize=(12, 8))
        sns.heatmap(pivot, annot=True, fmt='.1f', cmap='YlOrRd', 
                   cbar_kws={'label': 'Memory Usage (KB)'}, ax=ax,
                   linewidths=0.5, linecolor='gray')
        ax.set_title('Memory Usage Heatmap by Algorithm and Operation', fontsize=14, pad=20)
        ax.set_xlabel('Operation', fontsize=12)
        ax.set_ylabel('Algorithm', fontsize=12)
        
        plt.tight_layout()
        plt.savefig(self.plots_dir / filename, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"✓ Saved: {filename}")
    
    def plot_confidence_intervals(self, results: List[BenchmarkResult],
                                  filename: str = "confidence_intervals.png"):
        """Plot latency with 95% and 99% confidence intervals."""
        fig, axes = plt.subplots(1, 2, figsize=(16, 6))
        
        # KEM operations
        ax = axes[0]
        kem_data = [r for r in results if 'ML-KEM' in r.algorithm]
        
        for op in ['KeyGen', 'Encapsulation', 'Decapsulation']:
            op_data = [r for r in kem_data if r.operation == op]
            if op_data:
                algs = [r.algorithm for r in op_data]
                medians = [r.median_us for r in op_data]
                # Approximate CI using percentiles
                ci_95_lower = [r.median_us - (r.p95_us - r.median_us) for r in op_data]
                ci_95_upper = [r.p95_us for r in op_data]
                ci_99_lower = [r.median_us - (r.p99_us - r.median_us) for r in op_data]
                ci_99_upper = [r.p99_us for r in op_data]
                
                x = np.arange(len(algs))
                ax.errorbar(x, medians, 
                           yerr=[np.array(medians) - np.array(ci_95_lower),
                                 np.array(ci_95_upper) - np.array(medians)],
                           fmt='o', label=f'{op}', capsize=5, capthick=2, linewidth=2)
        
        ax.set_xticks(range(len(algs)))
        ax.set_xticklabels(algs, rotation=45, ha='right')
        ax.set_ylabel('Latency (μs)')
        ax.set_title('ML-KEM Latency with 95% Confidence Intervals')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # DSA operations
        ax = axes[1]
        dsa_data = [r for r in results if 'ML-DSA' in r.algorithm]
        
        for op in ['KeyGen', 'Sign', 'Verify']:
            op_data = [r for r in dsa_data if r.operation == op]
            if op_data:
                algs = [r.algorithm for r in op_data]
                medians = [r.median_us for r in op_data]
                ci_95_lower = [r.median_us - (r.p95_us - r.median_us) for r in op_data]
                ci_95_upper = [r.p95_us for r in op_data]
                
                x = np.arange(len(algs))
                ax.errorbar(x, medians,
                           yerr=[np.array(medians) - np.array(ci_95_lower),
                                 np.array(ci_95_upper) - np.array(medians)],
                           fmt='s', label=f'{op}', capsize=5, capthick=2, linewidth=2)
        
        ax.set_xticks(range(len(algs)))
        ax.set_xticklabels(algs, rotation=45, ha='right')
        ax.set_ylabel('Latency (μs)')
        ax.set_title('ML-DSA Latency with 95% Confidence Intervals')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(self.plots_dir / filename, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"✓ Saved: {filename}")
    
    def plot_variance_analysis(self, results: List[BenchmarkResult],
                               filename: str = "variance_analysis.png"):
        """Analyze and visualize performance variance."""
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # Prepare data
        data = []
        for r in results:
            # Calculate coefficient of variation
            cv = (r.std_dev_us / r.mean_us) * 100 if r.mean_us > 0 else 0
            data.append({
                'Algorithm': r.algorithm,
                'Operation': r.operation,
                'Mean (μs)': r.mean_us,
                'Std Dev (μs)': r.std_dev_us,
                'CV (%)': cv,
                'Type': 'KEM' if 'KEM' in r.algorithm else 'DSA'
            })
        
        df = pd.DataFrame(data)
        
        # Plot 1: Coefficient of Variation by algorithm
        ax = axes[0, 0]
        kem_df = df[df['Type'] == 'KEM']
        dsa_df = df[df['Type'] == 'DSA']
        
        x_kem = np.arange(len(kem_df['Algorithm'].unique()))
        x_dsa = np.arange(len(dsa_df['Algorithm'].unique()))
        
        for op in kem_df['Operation'].unique():
            op_data = kem_df[kem_df['Operation'] == op]
            ax.plot(x_kem, op_data.groupby('Algorithm')['CV (%)'].mean(), 
                   marker='o', label=f'KEM-{op}', linewidth=2)
        
        ax.set_xlabel('Algorithm')
        ax.set_ylabel('Coefficient of Variation (%)')
        ax.set_title('Performance Variability (Lower is Better)')
        ax.legend(fontsize=8)
        ax.grid(True, alpha=0.3)
        
        # Plot 2: Standard deviation distribution
        ax = axes[0, 1]
        kem_keygen = df[(df['Type'] == 'KEM') & (df['Operation'] == 'KeyGen')]
        dsa_keygen = df[(df['Type'] == 'DSA') & (df['Operation'] == 'KeyGen')]
        
        ax.bar(kem_keygen['Algorithm'], kem_keygen['Std Dev (μs)'], 
              alpha=0.7, label='KEM', color='steelblue')
        ax.bar(dsa_keygen['Algorithm'], dsa_keygen['Std Dev (μs)'], 
              alpha=0.7, label='DSA', color='coral')
        ax.set_ylabel('Standard Deviation (μs)')
        ax.set_title('KeyGen Standard Deviation')
        ax.legend()
        ax.grid(axis='y', alpha=0.3)
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        # Plot 3: Mean vs Std Dev scatter
        ax = axes[1, 0]
        for alg_type, color in [('KEM', 'steelblue'), ('DSA', 'coral')]:
            type_data = df[df['Type'] == alg_type]
            ax.scatter(type_data['Mean (μs)'], type_data['Std Dev (μs)'], 
                      alpha=0.6, s=100, c=color, label=alg_type, edgecolors='black')
        ax.set_xlabel('Mean Latency (μs)')
        ax.set_ylabel('Standard Deviation (μs)')
        ax.set_title('Latency vs Variability')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # Plot 4: Box plot for outlier detection
        ax = axes[1, 1]
        # This would need raw timing data; for now show CV distribution
        kem_cv = df[df['Type'] == 'KEM']['CV (%)']
        dsa_cv = df[df['Type'] == 'DSA']['CV (%)']
        ax.boxplot([kem_cv, dsa_cv], labels=['KEM', 'DSA'])
        ax.set_ylabel('Coefficient of Variation (%)')
        ax.set_title('CV Distribution (Outlier Detection)')
        ax.grid(axis='y', alpha=0.3)
        
        plt.suptitle('Performance Variance Analysis', fontsize=16, y=0.995)
        plt.tight_layout()
        plt.savefig(self.plots_dir / filename, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"✓ Saved: {filename}")
    
    def generate_all_advanced_plots(self, results: List[BenchmarkResult]):
        """Generate all advanced visualization plots."""
        print("\n" + "="*60)
        print("Generating Advanced Plots")
        print("="*60 + "\n")
        
        self.plot_kem_vs_dsa_comparison(results)
        self.plot_security_level_comparison(results)
        self.plot_memory_heatmap(results)
        self.plot_confidence_intervals(results)
        self.plot_variance_analysis(results)
        
        print(f"\n✓ All advanced plots saved to: {self.plots_dir}")
