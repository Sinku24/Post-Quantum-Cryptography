"""
Report generation module for benchmark results.
Exports data to CSV and Excel with summary statistics.
"""

import pandas as pd
from pathlib import Path
from typing import List, Dict
from datetime import datetime
import sys
sys.path.append(str(Path(__file__).parent.parent))
from benchmarks.utils import BenchmarkResult, get_system_info, format_size, format_time


class ReportGenerator:
    """Generate reports from benchmark results."""
    
    def __init__(self, output_dir: Path):
        """
        Initialize report generator.
        
        Args:
            output_dir: Directory to save reports
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def results_to_dataframe(self, results: List[BenchmarkResult]) -> pd.DataFrame:
        """Convert benchmark results to pandas DataFrame."""
        data = []
        for r in results:
            row = {
                'Algorithm': r.algorithm,
                'Operation': r.operation,
                'Iterations': r.iterations,
                'Median (μs)': round(r.median_us, 2),
                'Mean (μs)': round(r.mean_us, 2),
                'Std Dev (μs)': round(r.std_dev_us, 2),
                'Min (μs)': round(r.min_us, 2),
                'Max (μs)': round(r.max_us, 2),
                'P95 (μs)': round(r.p95_us, 2),
                'P99 (μs)': round(r.p99_us, 2),
                'Memory (KB)': round(r.memory_kb, 2),
                'Ops/sec': round(r.ops_per_sec, 2),
            }
            
            # Add size info if available
            if hasattr(r, 'sizes'):
                for key, value in r.sizes.items():
                    row[f'{key}'] = value
            
            data.append(row)
        
        return pd.DataFrame(data)
    
    def export_to_csv(self, results: List[BenchmarkResult], filename: str = None):
        """Export results to CSV file."""
        if filename is None:
            filename = f"benchmark_results_{self.timestamp}.csv"
        
        df = self.results_to_dataframe(results)
        filepath = self.output_dir / filename
        df.to_csv(filepath, index=False)
        print(f"✓ Exported CSV: {filename}")
        return filepath
    
    def export_to_excel(self, results: List[BenchmarkResult], kem_sizes: Dict, sig_sizes: Dict, filename: str = None):
        """Export results to Excel with multiple sheets."""
        if filename is None:
            filename = f"benchmark_report_{self.timestamp}.xlsx"
        
        filepath = self.output_dir / filename
        
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            # Main results
            df = self.results_to_dataframe(results)
            df.to_excel(writer, sheet_name='All Results', index=False)
            
            # ML-KEM results
            kem_results = [r for r in results if 'ML-KEM' in r.algorithm]
            if kem_results:
                kem_df = self.results_to_dataframe(kem_results)
                kem_df.to_excel(writer, sheet_name='ML-KEM', index=False)
            
            # ML-DSA results
            sig_results = [r for r in results if 'ML-DSA' in r.algorithm]
            if sig_results:
                sig_df = self.results_to_dataframe(sig_results)
                sig_df.to_excel(writer, sheet_name='ML-DSA', index=False)
            
            # Key sizes
            kem_size_df = pd.DataFrame.from_dict(kem_sizes, orient='index')
            kem_size_df.to_excel(writer, sheet_name='ML-KEM Sizes')
            
            sig_size_df = pd.DataFrame.from_dict(sig_sizes, orient='index')
            sig_size_df.to_excel(writer, sheet_name='ML-DSA Sizes')
            
            # System info
            sys_info = get_system_info()
            sys_df = pd.DataFrame([sys_info])
            sys_df.to_excel(writer, sheet_name='System Info', index=False)
        
        print(f"✓ Exported Excel: {filename}")
        return filepath
    
    def generate_summary_table(self, results: List[BenchmarkResult]) -> str:
        """Generate a text summary table."""
        lines = []
        lines.append("\n" + "="*80)
        lines.append("BENCHMARK SUMMARY")
        lines.append("="*80 + "\n")
        
        # Group by algorithm
        algorithms = set(r.algorithm for r in results)
        
        for alg in sorted(algorithms):
            lines.append(f"\n{alg}")
            lines.append("-" * 80)
            lines.append(f"{'Operation':<20} {'Median':<15} {'Mean':<15} {'Ops/sec':<15} {'Memory':<10}")
            lines.append("-" * 80)
            
            alg_results = [r for r in results if r.algorithm == alg]
            for r in alg_results:
                lines.append(
                    f"{r.operation:<20} "
                    f"{format_time(r.median_us):<15} "
                    f"{format_time(r.mean_us):<15} "
                    f"{r.ops_per_sec:>12,.0f}   "
                    f"{r.memory_kb:>6.1f} KB"
                )
        
        lines.append("\n" + "="*80 + "\n")
        
        summary = "\n".join(lines)
        
        # Save to file
        summary_file = self.output_dir / f"summary_{self.timestamp}.txt"
        with open(summary_file, 'w') as f:
            f.write(summary)
        
        print(summary)
        print(f"✓ Saved summary: {summary_file.name}")
        
        return summary
    
    def generate_comparison_table(self, results: List[BenchmarkResult], filename: str = None):
        """Generate a comparison table for academic papers."""
        if filename is None:
            filename = f"comparison_table_{self.timestamp}.csv"
        
        # Create pivot tables for easy comparison
        df = self.results_to_dataframe(results)
        
        # Latency comparison
        latency_pivot = df.pivot_table(
            index='Algorithm',
            columns='Operation',
            values='Median (μs)',
            aggfunc='first'
        )
        
        # Throughput comparison
        throughput_pivot = df.pivot_table(
            index='Algorithm',
            columns='Operation',
            values='Ops/sec',
            aggfunc='first'
        )
        
        # Combine into one file
        filepath = self.output_dir / filename
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            latency_pivot.to_excel(writer, sheet_name='Latency (μs)')
            # Excel sheet names cannot contain '/'. Use a safe alternative.
            throughput_pivot.to_excel(writer, sheet_name='Throughput (ops_per_sec)')
        
        print(f"✓ Exported comparison table: {filename}")
        return filepath
    
    def generate_all_reports(self, results: List[BenchmarkResult], kem_sizes: Dict, sig_sizes: Dict):
        """Generate all report formats."""
        print("\n" + "="*60)
        print("Generating Reports")
        print("="*60 + "\n")
        
        self.export_to_csv(results)
        self.export_to_excel(results, kem_sizes, sig_sizes)
        self.generate_summary_table(results)
        self.generate_comparison_table(results)
        
        print(f"\n✓ All reports saved to: {self.output_dir}")
