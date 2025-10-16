"""
Recommendation engine for PQC algorithm selection.
Provides use-case specific recommendations based on benchmark results.
"""

import pandas as pd
from typing import List, Dict, Tuple
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent))
from benchmarks.utils import BenchmarkResult


class RecommendationEngine:
    """Generate algorithm recommendations based on use cases and requirements."""
    
    def __init__(self, results: List[BenchmarkResult], kem_sizes: Dict, sig_sizes: Dict):
        """Initialize recommendation engine."""
        self.results = results
        self.kem_sizes = kem_sizes
        self.sig_sizes = sig_sizes
        self.df = self._prepare_data()
    
    def _prepare_data(self) -> pd.DataFrame:
        """Prepare comprehensive data for recommendations."""
        data = []
        for r in self.results:
            row = {
                'Algorithm': r.algorithm,
                'Operation': r.operation,
                'Latency_us': r.median_us,
                'Throughput': r.ops_per_sec,
                'Memory_KB': r.memory_kb,
                'Type': 'KEM' if 'KEM' in r.algorithm else 'DSA'
            }
            
            # Add sizes
            if hasattr(r, 'sizes'):
                for key, value in r.sizes.items():
                    row[key] = value
            
            data.append(row)
        
        return pd.DataFrame(data)
    
    def recommend_for_iot(self) -> Dict[str, str]:
        """
        Recommend algorithms for IoT/embedded devices.
        Priority: Low memory, small key sizes, acceptable latency.
        """
        recommendations = {}
        
        # KEM recommendation for IoT
        kem_data = self.df[(self.df['Type'] == 'KEM') & (self.df['Operation'] == 'KeyGen')]
        if not kem_data.empty:
            # Score based on memory and key sizes
            kem_data = kem_data.copy()
            kem_data['Score'] = (
                (1 / kem_data['Memory_KB']) * 0.4 +
                (1 / kem_data.get('public_key_bytes', 1000)) * 0.3 +
                (kem_data['Throughput'] / kem_data['Throughput'].max()) * 0.3
            )
            best_kem = kem_data.loc[kem_data['Score'].idxmax()]
            recommendations['KEM'] = best_kem['Algorithm']
            recommendations['KEM_Reason'] = (
                f"Lowest resource usage: {best_kem['Memory_KB']:.1f} KB memory, "
                f"{best_kem.get('public_key_bytes', 0)/1024:.2f} KB public key"
            )
        
        # DSA recommendation for IoT
        dsa_data = self.df[(self.df['Type'] == 'DSA') & (self.df['Operation'] == 'KeyGen')]
        if not dsa_data.empty:
            dsa_data = dsa_data.copy()
            dsa_data['Score'] = (
                (1 / dsa_data['Memory_KB']) * 0.4 +
                (1 / dsa_data.get('signature_bytes', 1000)) * 0.3 +
                (dsa_data['Throughput'] / dsa_data['Throughput'].max()) * 0.3
            )
            best_dsa = dsa_data.loc[dsa_data['Score'].idxmax()]
            recommendations['DSA'] = best_dsa['Algorithm']
            recommendations['DSA_Reason'] = (
                f"Smallest signatures: {best_dsa.get('signature_bytes', 0)/1024:.2f} KB, "
                f"low memory: {best_dsa['Memory_KB']:.1f} KB"
            )
        
        return recommendations
    
    def recommend_for_server(self) -> Dict[str, str]:
        """
        Recommend algorithms for server environments.
        Priority: High throughput, acceptable latency, memory not critical.
        """
        recommendations = {}
        
        # KEM recommendation for servers
        kem_data = self.df[(self.df['Type'] == 'KEM') & (self.df['Operation'] == 'Encapsulation')]
        if not kem_data.empty:
            # Prioritize throughput
            best_kem = kem_data.loc[kem_data['Throughput'].idxmax()]
            recommendations['KEM'] = best_kem['Algorithm']
            recommendations['KEM_Reason'] = (
                f"Highest throughput: {best_kem['Throughput']:,.0f} ops/sec, "
                f"latency: {best_kem['Latency_us']:.1f} μs"
            )
        
        # DSA recommendation for servers
        dsa_data = self.df[(self.df['Type'] == 'DSA') & (self.df['Operation'] == 'Sign')]
        if not dsa_data.empty:
            best_dsa = dsa_data.loc[dsa_data['Throughput'].idxmax()]
            recommendations['DSA'] = best_dsa['Algorithm']
            recommendations['DSA_Reason'] = (
                f"Fastest signing: {best_dsa['Throughput']:,.0f} ops/sec, "
                f"latency: {best_dsa['Latency_us']:.1f} μs"
            )
        
        return recommendations
    
    def recommend_for_mobile(self) -> Dict[str, str]:
        """
        Recommend algorithms for mobile devices.
        Priority: Balanced latency and memory, moderate key sizes.
        """
        recommendations = {}
        
        # KEM recommendation for mobile
        kem_data = self.df[(self.df['Type'] == 'KEM') & (self.df['Operation'] == 'KeyGen')]
        if not kem_data.empty:
            kem_data = kem_data.copy()
            # Balanced score
            kem_data['Score'] = (
                (kem_data['Throughput'] / kem_data['Throughput'].max()) * 0.4 +
                (1 / (kem_data['Latency_us'] / kem_data['Latency_us'].min())) * 0.3 +
                (1 / (kem_data['Memory_KB'] / kem_data['Memory_KB'].min())) * 0.3
            )
            best_kem = kem_data.loc[kem_data['Score'].idxmax()]
            recommendations['KEM'] = best_kem['Algorithm']
            recommendations['KEM_Reason'] = (
                f"Balanced performance: {best_kem['Latency_us']:.1f} μs latency, "
                f"{best_kem['Memory_KB']:.1f} KB memory"
            )
        
        # DSA recommendation for mobile
        dsa_data = self.df[(self.df['Type'] == 'DSA') & (self.df['Operation'] == 'Sign')]
        if not dsa_data.empty:
            dsa_data = dsa_data.copy()
            dsa_data['Score'] = (
                (dsa_data['Throughput'] / dsa_data['Throughput'].max()) * 0.4 +
                (1 / (dsa_data['Latency_us'] / dsa_data['Latency_us'].min())) * 0.3 +
                (1 / (dsa_data['Memory_KB'] / dsa_data['Memory_KB'].min())) * 0.3
            )
            best_dsa = dsa_data.loc[dsa_data['Score'].idxmax()]
            recommendations['DSA'] = best_dsa['Algorithm']
            recommendations['DSA_Reason'] = (
                f"Balanced: {best_dsa['Latency_us']:.1f} μs sign latency, "
                f"{best_dsa['Memory_KB']:.1f} KB memory"
            )
        
        return recommendations
    
    def recommend_by_security_level(self, level: int) -> Dict[str, str]:
        """
        Recommend algorithms for specific NIST security level.
        
        Args:
            level: NIST security level (1, 2, 3, or 5)
        
        Returns:
            Recommendations for the specified security level
        """
        security_map = {
            1: {'KEM': 'ML-KEM-512', 'DSA': None},
            2: {'KEM': None, 'DSA': 'ML-DSA-44'},
            3: {'KEM': 'ML-KEM-768', 'DSA': 'ML-DSA-65'},
            5: {'KEM': 'ML-KEM-1024', 'DSA': 'ML-DSA-87'}
        }
        
        recommendations = {}
        level_algs = security_map.get(level, {})
        
        for alg_type, alg_name in level_algs.items():
            if alg_name:
                # Get performance data
                alg_data = self.df[self.df['Algorithm'] == alg_name]
                if not alg_data.empty:
                    keygen = alg_data[alg_data['Operation'] == 'KeyGen'].iloc[0]
                    recommendations[alg_type] = alg_name
                    recommendations[f'{alg_type}_Performance'] = (
                        f"KeyGen: {keygen['Latency_us']:.1f} μs, "
                        f"Throughput: {keygen['Throughput']:,.0f} ops/sec, "
                        f"Memory: {keygen['Memory_KB']:.1f} KB"
                    )
        
        return recommendations
    
    def analyze_tradeoffs(self) -> pd.DataFrame:
        """
        Analyze security-performance trade-offs across all algorithms.
        
        Returns:
            DataFrame with trade-off analysis
        """
        security_levels = {
            'ML-KEM-512': 1, 'ML-KEM-768': 3, 'ML-KEM-1024': 5,
            'ML-DSA-44': 2, 'ML-DSA-65': 3, 'ML-DSA-87': 5
        }
        
        tradeoff_data = []
        keygen_data = self.df[self.df['Operation'] == 'KeyGen']
        
        for _, row in keygen_data.iterrows():
            alg = row['Algorithm']
            sec_level = security_levels.get(alg, 0)
            
            tradeoff_data.append({
                'Algorithm': alg,
                'Security_Level': sec_level,
                'Latency_us': row['Latency_us'],
                'Throughput_ops_s': row['Throughput'],
                'Memory_KB': row['Memory_KB'],
                'PublicKey_KB': row.get('public_key_bytes', 0) / 1024,
                'SecretKey_KB': row.get('secret_key_bytes', 0) / 1024,
                'Performance_Score': row['Throughput'] / row['Latency_us'],
                'Efficiency_Score': row['Throughput'] / row['Memory_KB']
            })
        
        df = pd.DataFrame(tradeoff_data)
        df = df.sort_values(['Security_Level', 'Performance_Score'], ascending=[True, False])
        return df
    
    def generate_recommendation_report(self, output_path: Path):
        """Generate comprehensive recommendation report."""
        report_lines = []
        report_lines.append("="*80)
        report_lines.append("PQC ALGORITHM RECOMMENDATION REPORT")
        report_lines.append("="*80)
        report_lines.append("")
        
        # Use case recommendations
        report_lines.append("1. USE CASE RECOMMENDATIONS")
        report_lines.append("-" * 80)
        
        report_lines.append("\n📱 IoT / Embedded Devices:")
        iot_rec = self.recommend_for_iot()
        for key, value in iot_rec.items():
            report_lines.append(f"  {key}: {value}")
        
        report_lines.append("\n🖥️  Server / Data Center:")
        server_rec = self.recommend_for_server()
        for key, value in server_rec.items():
            report_lines.append(f"  {key}: {value}")
        
        report_lines.append("\n📱 Mobile Devices:")
        mobile_rec = self.recommend_for_mobile()
        for key, value in mobile_rec.items():
            report_lines.append(f"  {key}: {value}")
        
        report_lines.append("")
        
        # Security level recommendations
        report_lines.append("2. RECOMMENDATIONS BY SECURITY LEVEL")
        report_lines.append("-" * 80)
        for level in [1, 2, 3, 5]:
            report_lines.append(f"\nNIST Level {level}:")
            level_rec = self.recommend_by_security_level(level)
            for key, value in level_rec.items():
                if not key.endswith('_Performance'):
                    report_lines.append(f"  {key}: {value}")
                    perf_key = f"{key}_Performance"
                    if perf_key in level_rec:
                        report_lines.append(f"    {level_rec[perf_key]}")
        
        report_lines.append("")
        
        # Trade-off analysis
        report_lines.append("3. SECURITY-PERFORMANCE TRADE-OFF ANALYSIS")
        report_lines.append("-" * 80)
        tradeoffs = self.analyze_tradeoffs()
        report_lines.append(tradeoffs.to_string(index=False))
        report_lines.append("")
        
        # General recommendations
        report_lines.append("4. GENERAL RECOMMENDATIONS")
        report_lines.append("-" * 80)
        report_lines.append("""
When to use ML-KEM-512:
  ✓ IoT devices with limited resources
  ✓ Applications requiring fast key generation
  ✓ Scenarios where NIST Level 1 security is sufficient
  ✓ High-volume key exchanges

When to use ML-KEM-768:
  ✓ General-purpose applications (recommended default)
  ✓ Web servers and TLS connections
  ✓ Mobile applications
  ✓ Balance between security and performance

When to use ML-KEM-1024:
  ✓ High-security applications (government, finance)
  ✓ Long-term data protection
  ✓ When computational resources are not constrained
  ✓ Future-proofing against cryptanalysis advances

When to use ML-DSA-44:
  ✓ Firmware signing with size constraints
  ✓ IoT device authentication
  ✓ Applications with frequent signature generation
  ✓ NIST Level 2 security requirements

When to use ML-DSA-65:
  ✓ Code signing and software distribution
  ✓ Document signing
  ✓ General-purpose digital signatures (recommended default)
  ✓ Balance between signature size and security

When to use ML-DSA-87:
  ✓ High-value transactions
  ✓ Legal documents and contracts
  ✓ Long-term archival signatures
  ✓ Maximum security requirements
        """)
        
        report_lines.append("="*80)
        
        # Save report
        report_text = "\n".join(report_lines)
        output_file = output_path / "recommendation_report.txt"
        with open(output_file, 'w') as f:
            f.write(report_text)
        
        print(f"✓ Recommendation report saved: {output_file}")
        return report_text
    
    def export_recommendations_to_excel(self, output_path: Path):
        """Export recommendations to Excel."""
        excel_file = output_path / "recommendations.xlsx"
        
        with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
            # Use case recommendations
            use_cases = {
                'IoT': self.recommend_for_iot(),
                'Server': self.recommend_for_server(),
                'Mobile': self.recommend_for_mobile()
            }
            use_case_df = pd.DataFrame(use_cases).T
            use_case_df.to_excel(writer, sheet_name='Use_Cases')
            
            # Security level recommendations
            sec_levels = {}
            for level in [1, 2, 3, 5]:
                sec_levels[f'Level_{level}'] = self.recommend_by_security_level(level)
            sec_level_df = pd.DataFrame(sec_levels).T
            sec_level_df.to_excel(writer, sheet_name='Security_Levels')
            
            # Trade-off analysis
            tradeoffs = self.analyze_tradeoffs()
            tradeoffs.to_excel(writer, sheet_name='Tradeoffs', index=False)
        
        print(f"✓ Recommendations Excel saved: {excel_file}")
