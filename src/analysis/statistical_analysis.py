"""
Statistical analysis module for benchmark results.
Provides confidence intervals, outlier detection, and variance analysis.
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Tuple
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent))
from benchmarks.utils import BenchmarkResult


class StatisticalAnalyzer:
    """Perform statistical analysis on benchmark results."""
    
    def __init__(self, results: List[BenchmarkResult]):
        """Initialize analyzer with benchmark results."""
        self.results = results
        self.df = self._results_to_dataframe()
    
    def _results_to_dataframe(self) -> pd.DataFrame:
        """Convert results to DataFrame for analysis."""
        data = []
        for r in self.results:
            data.append({
                'Algorithm': r.algorithm,
                'Operation': r.operation,
                'Mean': r.mean_us,
                'Median': r.median_us,
                'StdDev': r.std_dev_us,
                'Min': r.min_us,
                'Max': r.max_us,
                'P95': r.p95_us,
                'P99': r.p99_us,
                'Memory': r.memory_kb,
                'Throughput': r.ops_per_sec,
                'Iterations': r.iterations
            })
        return pd.DataFrame(data)
    
    def calculate_confidence_intervals(self, confidence_level: float = 0.95) -> pd.DataFrame:
        """
        Calculate confidence intervals for all results.
        
        Args:
            confidence_level: Confidence level (0.95 for 95%, 0.99 for 99%)
        
        Returns:
            DataFrame with confidence intervals
        """
        from scipy import stats
        
        ci_data = []
        for r in self.results:
            # Approximate CI using standard error
            # SE = std_dev / sqrt(n)
            se = r.std_dev_us / np.sqrt(r.iterations)
            
            # Z-score for confidence level
            if confidence_level == 0.95:
                z = 1.96
            elif confidence_level == 0.99:
                z = 2.576
            else:
                z = stats.norm.ppf((1 + confidence_level) / 2)
            
            margin = z * se
            ci_lower = r.mean_us - margin
            ci_upper = r.mean_us + margin
            
            ci_data.append({
                'Algorithm': r.algorithm,
                'Operation': r.operation,
                'Mean': r.mean_us,
                'CI_Lower': ci_lower,
                'CI_Upper': ci_upper,
                'Margin': margin,
                'Confidence': f'{confidence_level*100:.0f}%'
            })
        
        return pd.DataFrame(ci_data)
    
    def detect_outliers(self, method: str = 'iqr') -> Dict[str, List[str]]:
        """
        Detect outliers in performance measurements.
        
        Args:
            method: 'iqr' (Interquartile Range) or 'zscore'
        
        Returns:
            Dictionary mapping algorithm+operation to outlier status
        """
        outliers = {}
        
        for alg in self.df['Algorithm'].unique():
            for op in self.df['Operation'].unique():
                subset = self.df[(self.df['Algorithm'] == alg) & 
                                (self.df['Operation'] == op)]
                
                if subset.empty:
                    continue
                
                key = f"{alg}-{op}"
                
                if method == 'iqr':
                    Q1 = subset['Mean'].quantile(0.25)
                    Q3 = subset['Mean'].quantile(0.75)
                    IQR = Q3 - Q1
                    lower_bound = Q1 - 1.5 * IQR
                    upper_bound = Q3 + 1.5 * IQR
                    
                    is_outlier = (subset['Mean'] < lower_bound) | (subset['Mean'] > upper_bound)
                    if is_outlier.any():
                        outliers[key] = 'Potential outlier detected'
                
                elif method == 'zscore':
                    z_scores = np.abs((subset['Mean'] - subset['Mean'].mean()) / subset['Mean'].std())
                    if (z_scores > 3).any():
                        outliers[key] = 'Outlier detected (z-score > 3)'
        
        return outliers
    
    def analyze_variance(self) -> pd.DataFrame:
        """
        Analyze performance variance across algorithms and operations.
        
        Returns:
            DataFrame with variance metrics
        """
        variance_data = []
        
        for r in self.results:
            # Coefficient of Variation (CV)
            cv = (r.std_dev_us / r.mean_us * 100) if r.mean_us > 0 else 0
            
            # Relative Standard Deviation
            rsd = (r.std_dev_us / r.mean_us) if r.mean_us > 0 else 0
            
            # Range as percentage of mean
            range_pct = ((r.max_us - r.min_us) / r.mean_us * 100) if r.mean_us > 0 else 0
            
            variance_data.append({
                'Algorithm': r.algorithm,
                'Operation': r.operation,
                'Mean (μs)': r.mean_us,
                'StdDev (μs)': r.std_dev_us,
                'CV (%)': cv,
                'RSD': rsd,
                'Range (%)': range_pct,
                'Stability': 'High' if cv < 5 else 'Medium' if cv < 10 else 'Low'
            })
        
        return pd.DataFrame(variance_data)
    
    def compare_algorithms(self, operation: str = 'KeyGen') -> pd.DataFrame:
        """
        Compare algorithms for a specific operation.
        
        Args:
            operation: Operation to compare (KeyGen, Encapsulation, etc.)
        
        Returns:
            Comparison DataFrame sorted by performance
        """
        op_data = self.df[self.df['Operation'] == operation].copy()
        
        if op_data.empty:
            return pd.DataFrame()
        
        # Calculate relative performance (normalized to fastest)
        fastest = op_data['Median'].min()
        op_data['Relative_Speed'] = op_data['Median'] / fastest
        op_data['Slowdown_Factor'] = op_data['Relative_Speed']
        
        # Sort by median latency
        op_data = op_data.sort_values('Median')
        
        return op_data[['Algorithm', 'Median', 'Mean', 'StdDev', 
                       'Throughput', 'Memory', 'Slowdown_Factor']]
    
    def generate_statistical_report(self, output_path: Path):
        """Generate comprehensive statistical analysis report."""
        report_lines = []
        report_lines.append("="*80)
        report_lines.append("STATISTICAL ANALYSIS REPORT")
        report_lines.append("="*80)
        report_lines.append("")
        
        # 1. Confidence Intervals
        report_lines.append("1. CONFIDENCE INTERVALS (95%)")
        report_lines.append("-" * 80)
        ci_95 = self.calculate_confidence_intervals(0.95)
        report_lines.append(ci_95.to_string(index=False))
        report_lines.append("")
        
        # 2. Variance Analysis
        report_lines.append("2. VARIANCE ANALYSIS")
        report_lines.append("-" * 80)
        variance = self.analyze_variance()
        report_lines.append(variance.to_string(index=False))
        report_lines.append("")
        
        # 3. Outlier Detection
        report_lines.append("3. OUTLIER DETECTION")
        report_lines.append("-" * 80)
        outliers = self.detect_outliers()
        if outliers:
            for key, status in outliers.items():
                report_lines.append(f"  {key}: {status}")
        else:
            report_lines.append("  No outliers detected")
        report_lines.append("")
        
        # 4. Algorithm Comparisons
        report_lines.append("4. ALGORITHM COMPARISONS")
        report_lines.append("-" * 80)
        for op in ['KeyGen', 'Encapsulation', 'Sign']:
            comparison = self.compare_algorithms(op)
            if not comparison.empty:
                report_lines.append(f"\n{op}:")
                report_lines.append(comparison.to_string(index=False))
        report_lines.append("")
        
        # 5. Summary Statistics
        report_lines.append("5. SUMMARY STATISTICS")
        report_lines.append("-" * 80)
        summary = self.df.groupby(['Algorithm', 'Operation']).agg({
            'Mean': ['mean', 'std'],
            'Throughput': ['mean', 'max'],
            'Memory': ['mean', 'max']
        }).round(2)
        report_lines.append(summary.to_string())
        report_lines.append("")
        
        report_lines.append("="*80)
        
        # Save report
        report_text = "\n".join(report_lines)
        output_file = output_path / "statistical_analysis_report.txt"
        with open(output_file, 'w') as f:
            f.write(report_text)
        
        print(f"✓ Statistical analysis report saved: {output_file}")
        return report_text
    
    def export_analysis_to_excel(self, output_path: Path):
        """Export all statistical analyses to Excel."""
        excel_file = output_path / "statistical_analysis.xlsx"
        
        with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
            # Confidence intervals
            ci_95 = self.calculate_confidence_intervals(0.95)
            ci_95.to_excel(writer, sheet_name='CI_95', index=False)
            
            ci_99 = self.calculate_confidence_intervals(0.99)
            ci_99.to_excel(writer, sheet_name='CI_99', index=False)
            
            # Variance analysis
            variance = self.analyze_variance()
            variance.to_excel(writer, sheet_name='Variance', index=False)
            
            # Comparisons
            for op in ['KeyGen', 'Encapsulation', 'Decapsulation', 'Sign', 'Verify']:
                comparison = self.compare_algorithms(op)
                if not comparison.empty:
                    sheet_name = f'Compare_{op}'[:31]  # Excel limit
                    comparison.to_excel(writer, sheet_name=sheet_name, index=False)
        
        print(f"✓ Statistical analysis Excel saved: {excel_file}")
