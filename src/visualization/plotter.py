"""
Visualization module for PQC benchmark results.
Generates publication-ready plots and charts.
"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from pathlib import Path
from typing import List, Dict
import sys
sys.path.append(str(Path(__file__).parent.parent))
from benchmarks.utils import BenchmarkResult


# Set publication-quality style
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 11
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['xtick.labelsize'] = 10
plt.rcParams['ytick.labelsize'] = 10
plt.rcParams['legend.fontsize'] = 10


class BenchmarkPlotter:
    """Generate plots from benchmark results."""
    
    def __init__(self, output_dir: Path):
        """
        Initialize plotter.
        
        Args:
            output_dir: Directory to save plots
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def plot_kem_latency_comparison(self, results: List[BenchmarkResult], filename: str = "kem_latency.png"):
        """Plot ML-KEM operation latencies."""
        # Prepare data
        data = []
        for r in results:
            if 'ML-KEM' in r.algorithm:
                data.append({
                    'Algorithm': r.algorithm,
                    'Operation': r.operation,
                    'Latency (μs)': r.median_us
                })
        
        df = pd.DataFrame(data)
        
        # Create grouped bar chart
        fig, ax = plt.subplots(figsize=(12, 6))
        
        algorithms = df['Algorithm'].unique()
        operations = df['Operation'].unique()
        x = np.arange(len(algorithms))
        width = 0.25
        
        for i, op in enumerate(operations):
            op_data = df[df['Operation'] == op]
            values = [op_data[op_data['Algorithm'] == alg]['Latency (μs)'].values[0] 
                     if len(op_data[op_data['Algorithm'] == alg]) > 0 else 0 
                     for alg in algorithms]
            ax.bar(x + i * width, values, width, label=op)
        
        ax.set_xlabel('Algorithm')
        ax.set_ylabel('Latency (μs)')
        ax.set_title('ML-KEM Operation Latency Comparison')
        ax.set_xticks(x + width)
        ax.set_xticklabels(algorithms)
        ax.legend()
        ax.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(self.output_dir / filename, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"✓ Saved: {filename}")
    
    def plot_signature_latency_comparison(self, results: List[BenchmarkResult], filename: str = "signature_latency.png"):
        """Plot ML-DSA operation latencies."""
        # Prepare data
        data = []
        for r in results:
            if 'ML-DSA' in r.algorithm:
                data.append({
                    'Algorithm': r.algorithm,
                    'Operation': r.operation,
                    'Latency (μs)': r.median_us
                })
        
        df = pd.DataFrame(data)
        
        # Create grouped bar chart
        fig, ax = plt.subplots(figsize=(12, 6))
        
        algorithms = df['Algorithm'].unique()
        operations = df['Operation'].unique()
        x = np.arange(len(algorithms))
        width = 0.25
        
        for i, op in enumerate(operations):
            op_data = df[df['Operation'] == op]
            values = [op_data[op_data['Algorithm'] == alg]['Latency (μs)'].values[0] 
                     if len(op_data[op_data['Algorithm'] == alg]) > 0 else 0 
                     for alg in algorithms]
            ax.bar(x + i * width, values, width, label=op)
        
        ax.set_xlabel('Algorithm')
        ax.set_ylabel('Latency (μs)')
        ax.set_title('ML-DSA Operation Latency Comparison')
        ax.set_xticks(x + width)
        ax.set_xticklabels(algorithms)
        ax.legend()
        ax.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(self.output_dir / filename, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"✓ Saved: {filename}")
    
    def plot_key_sizes(self, kem_sizes: Dict, sig_sizes: Dict, filename: str = "key_sizes.png"):
        """Plot key and artifact sizes."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        # ML-KEM sizes
        kem_data = []
        for alg, sizes in kem_sizes.items():
            kem_data.append({
                'Algorithm': alg,
                'Public Key': sizes['public_key'] / 1024,
                'Secret Key': sizes['secret_key'] / 1024,
                'Ciphertext': sizes['ciphertext'] / 1024,
            })
        
        kem_df = pd.DataFrame(kem_data)
        kem_df.set_index('Algorithm').plot(kind='bar', ax=ax1, width=0.8)
        ax1.set_ylabel('Size (KB)')
        ax1.set_title('ML-KEM Key and Ciphertext Sizes')
        ax1.legend(loc='upper left')
        ax1.grid(axis='y', alpha=0.3)
        ax1.set_xticklabels(ax1.get_xticklabels(), rotation=45, ha='right')
        
        # ML-DSA sizes
        sig_data = []
        for alg, sizes in sig_sizes.items():
            sig_data.append({
                'Algorithm': alg,
                'Public Key': sizes['public_key'] / 1024,
                'Secret Key': sizes['secret_key'] / 1024,
                'Signature': sizes['signature'] / 1024,
            })
        
        sig_df = pd.DataFrame(sig_data)
        sig_df.set_index('Algorithm').plot(kind='bar', ax=ax2, width=0.8)
        ax2.set_ylabel('Size (KB)')
        ax2.set_title('ML-DSA Key and Signature Sizes')
        ax2.legend(loc='upper left')
        ax2.grid(axis='y', alpha=0.3)
        ax2.set_xticklabels(ax2.get_xticklabels(), rotation=45, ha='right')
        
        plt.tight_layout()
        plt.savefig(self.output_dir / filename, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"✓ Saved: {filename}")
    
    def plot_throughput_comparison(self, results: List[BenchmarkResult], filename: str = "throughput.png"):
        """Plot operations per second."""
        data = []
        for r in results:
            data.append({
                'Algorithm': r.algorithm,
                'Operation': r.operation,
                'Ops/sec': r.ops_per_sec
            })
        
        df = pd.DataFrame(data)
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        # ML-KEM throughput
        kem_df = df[df['Algorithm'].str.contains('ML-KEM')]
        if not kem_df.empty:
            pivot_kem = kem_df.pivot(index='Algorithm', columns='Operation', values='Ops/sec')
            pivot_kem.plot(kind='bar', ax=ax1, width=0.8)
            ax1.set_ylabel('Operations per Second')
            ax1.set_title('ML-KEM Throughput')
            ax1.legend(loc='upper right')
            ax1.grid(axis='y', alpha=0.3)
            ax1.set_xticklabels(ax1.get_xticklabels(), rotation=45, ha='right')
        
        # ML-DSA throughput
        sig_df = df[df['Algorithm'].str.contains('ML-DSA')]
        if not sig_df.empty:
            pivot_sig = sig_df.pivot(index='Algorithm', columns='Operation', values='Ops/sec')
            pivot_sig.plot(kind='bar', ax=ax2, width=0.8)
            ax2.set_ylabel('Operations per Second')
            ax2.set_title('ML-DSA Throughput')
            ax2.legend(loc='upper right')
            ax2.grid(axis='y', alpha=0.3)
            ax2.set_xticklabels(ax2.get_xticklabels(), rotation=45, ha='right')
        
        plt.tight_layout()
        plt.savefig(self.output_dir / filename, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"✓ Saved: {filename}")
    
    def plot_memory_usage(self, results: List[BenchmarkResult], filename: str = "memory_usage.png"):
        """Plot memory usage comparison."""
        data = []
        for r in results:
            data.append({
                'Algorithm': r.algorithm,
                'Operation': r.operation,
                'Memory (KB)': r.memory_kb
            })
        
        df = pd.DataFrame(data)
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Grouped bar chart
        algorithms = df['Algorithm'].unique()
        operations = df['Operation'].unique()
        x = np.arange(len(algorithms))
        width = 0.8 / len(operations)
        
        for i, op in enumerate(operations):
            op_data = df[df['Operation'] == op]
            values = [op_data[op_data['Algorithm'] == alg]['Memory (KB)'].values[0] 
                     if len(op_data[op_data['Algorithm'] == alg]) > 0 else 0 
                     for alg in algorithms]
            ax.bar(x + i * width, values, width, label=op)
        
        ax.set_xlabel('Algorithm')
        ax.set_ylabel('Memory Usage (KB)')
        ax.set_title('Memory Usage Comparison')
        ax.set_xticks(x + width * (len(operations) - 1) / 2)
        ax.set_xticklabels(algorithms, rotation=45, ha='right')
        ax.legend()
        ax.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(self.output_dir / filename, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"✓ Saved: {filename}")
    
    def generate_all_plots(self, results: List[BenchmarkResult], kem_sizes: Dict, sig_sizes: Dict):
        """Generate all visualization plots."""
        print("\n" + "="*60)
        print("Generating Plots")
        print("="*60 + "\n")
        
        self.plot_kem_latency_comparison(results)
        self.plot_signature_latency_comparison(results)
        self.plot_key_sizes(kem_sizes, sig_sizes)
        self.plot_throughput_comparison(results)
        self.plot_memory_usage(results)
        
        print(f"\n✓ All plots saved to: {self.output_dir}")
