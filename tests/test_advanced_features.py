"""
Tests for advanced analysis and visualization features.
"""

import pytest
import sys
from pathlib import Path
import tempfile

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from benchmarks.utils import BenchmarkResult
from visualization.advanced_plotter import AdvancedPlotter
from analysis.statistical_analysis import StatisticalAnalyzer
from analysis.recommendations import RecommendationEngine


@pytest.fixture
def sample_results():
    """Create sample benchmark results for testing."""
    results = []
    
    # ML-KEM results
    for alg in ['ML-KEM-512', 'ML-KEM-768', 'ML-KEM-1024']:
        for op in ['KeyGen', 'Encapsulation', 'Decapsulation']:
            result = BenchmarkResult(
                algorithm=alg,
                operation=op,
                iterations=100,
                median_us=50.0 + hash(alg + op) % 100,
                mean_us=52.0 + hash(alg + op) % 100,
                std_dev_us=5.0,
                min_us=45.0,
                max_us=65.0,
                p95_us=60.0,
                p99_us=63.0,
                memory_kb=128.0 + hash(alg) % 100,
                ops_per_sec=15000.0
            )
            result.sizes = {
                'public_key_bytes': 800 + hash(alg) % 500,
                'secret_key_bytes': 1600 + hash(alg) % 1000,
                'ciphertext_bytes': 768 + hash(alg) % 500
            }
            results.append(result)
    
    # ML-DSA results
    for alg in ['ML-DSA-44', 'ML-DSA-65', 'ML-DSA-87']:
        for op in ['KeyGen', 'Sign', 'Verify']:
            result = BenchmarkResult(
                algorithm=alg,
                operation=op,
                iterations=100,
                median_us=60.0 + hash(alg + op) % 100,
                mean_us=62.0 + hash(alg + op) % 100,
                std_dev_us=6.0,
                min_us=50.0,
                max_us=75.0,
                p95_us=70.0,
                p99_us=73.0,
                memory_kb=150.0 + hash(alg) % 100,
                ops_per_sec=12000.0
            )
            result.sizes = {
                'public_key_bytes': 1300 + hash(alg) % 700,
                'secret_key_bytes': 2500 + hash(alg) % 1500,
                'signature_bytes': 2400 + hash(alg) % 1200
            }
            results.append(result)
    
    return results


@pytest.fixture
def sample_sizes():
    """Create sample size dictionaries."""
    kem_sizes = {
        'ML-KEM-512': {'public_key': 800, 'secret_key': 1632, 'ciphertext': 768},
        'ML-KEM-768': {'public_key': 1184, 'secret_key': 2400, 'ciphertext': 1088},
        'ML-KEM-1024': {'public_key': 1568, 'secret_key': 3168, 'ciphertext': 1568}
    }
    
    sig_sizes = {
        'ML-DSA-44': {'public_key': 1312, 'secret_key': 2560, 'signature': 2420},
        'ML-DSA-65': {'public_key': 1952, 'secret_key': 4032, 'signature': 3309},
        'ML-DSA-87': {'public_key': 2592, 'secret_key': 4896, 'signature': 4627}
    }
    
    return kem_sizes, sig_sizes


class TestAdvancedPlotter:
    """Test advanced visualization features."""
    
    def test_plotter_initialization(self):
        """Test plotter can be initialized."""
        with tempfile.TemporaryDirectory() as tmpdir:
            plotter = AdvancedPlotter(Path(tmpdir))
            assert plotter.output_dir.exists()
            assert plotter.plots_dir.exists()
    
    def test_kem_vs_dsa_comparison(self, sample_results):
        """Test KEM vs DSA comparison plot generation."""
        with tempfile.TemporaryDirectory() as tmpdir:
            plotter = AdvancedPlotter(Path(tmpdir))
            # Should not raise exception
            plotter.plot_kem_vs_dsa_comparison(sample_results)
            # Check file was created
            assert (plotter.plots_dir / 'kem_vs_dsa_comparison.png').exists()
    
    def test_security_level_comparison(self, sample_results):
        """Test security level comparison plot generation."""
        with tempfile.TemporaryDirectory() as tmpdir:
            plotter = AdvancedPlotter(Path(tmpdir))
            plotter.plot_security_level_comparison(sample_results)
            assert (plotter.plots_dir / 'security_level_comparison.png').exists()
    
    def test_memory_heatmap(self, sample_results):
        """Test memory heatmap generation."""
        with tempfile.TemporaryDirectory() as tmpdir:
            plotter = AdvancedPlotter(Path(tmpdir))
            plotter.plot_memory_heatmap(sample_results)
            assert (plotter.plots_dir / 'memory_heatmap.png').exists()


class TestStatisticalAnalyzer:
    """Test statistical analysis features."""
    
    def test_analyzer_initialization(self, sample_results):
        """Test analyzer can be initialized."""
        analyzer = StatisticalAnalyzer(sample_results)
        assert len(analyzer.results) > 0
        assert not analyzer.df.empty
    
    def test_confidence_intervals(self, sample_results):
        """Test confidence interval calculation."""
        analyzer = StatisticalAnalyzer(sample_results)
        ci_95 = analyzer.calculate_confidence_intervals(0.95)
        
        assert not ci_95.empty
        assert 'CI_Lower' in ci_95.columns
        assert 'CI_Upper' in ci_95.columns
        assert all(ci_95['CI_Lower'] <= ci_95['Mean'])
        assert all(ci_95['CI_Upper'] >= ci_95['Mean'])
    
    def test_outlier_detection(self, sample_results):
        """Test outlier detection."""
        analyzer = StatisticalAnalyzer(sample_results)
        outliers = analyzer.detect_outliers(method='iqr')
        
        # Should return a dictionary (may be empty)
        assert isinstance(outliers, dict)
    
    def test_variance_analysis(self, sample_results):
        """Test variance analysis."""
        analyzer = StatisticalAnalyzer(sample_results)
        variance_df = analyzer.analyze_variance()
        
        assert not variance_df.empty
        assert 'CV (%)' in variance_df.columns
        assert 'Stability' in variance_df.columns
    
    def test_algorithm_comparison(self, sample_results):
        """Test algorithm comparison."""
        analyzer = StatisticalAnalyzer(sample_results)
        comparison = analyzer.compare_algorithms('KeyGen')
        
        assert not comparison.empty
        assert 'Algorithm' in comparison.columns
        assert 'Slowdown_Factor' in comparison.columns


class TestRecommendationEngine:
    """Test recommendation engine features."""
    
    def test_engine_initialization(self, sample_results, sample_sizes):
        """Test engine can be initialized."""
        kem_sizes, sig_sizes = sample_sizes
        engine = RecommendationEngine(sample_results, kem_sizes, sig_sizes)
        assert not engine.df.empty
    
    def test_iot_recommendations(self, sample_results, sample_sizes):
        """Test IoT recommendations."""
        kem_sizes, sig_sizes = sample_sizes
        engine = RecommendationEngine(sample_results, kem_sizes, sig_sizes)
        rec = engine.recommend_for_iot()
        
        assert 'KEM' in rec or 'DSA' in rec
        if 'KEM' in rec:
            assert 'ML-KEM' in rec['KEM']
    
    def test_server_recommendations(self, sample_results, sample_sizes):
        """Test server recommendations."""
        kem_sizes, sig_sizes = sample_sizes
        engine = RecommendationEngine(sample_results, kem_sizes, sig_sizes)
        rec = engine.recommend_for_server()
        
        assert 'KEM' in rec or 'DSA' in rec
    
    def test_security_level_recommendations(self, sample_results, sample_sizes):
        """Test security level recommendations."""
        kem_sizes, sig_sizes = sample_sizes
        engine = RecommendationEngine(sample_results, kem_sizes, sig_sizes)
        
        for level in [1, 3, 5]:
            rec = engine.recommend_by_security_level(level)
            # Should return a dictionary (may have KEM or DSA)
            assert isinstance(rec, dict)
    
    def test_tradeoff_analysis(self, sample_results, sample_sizes):
        """Test trade-off analysis."""
        kem_sizes, sig_sizes = sample_sizes
        engine = RecommendationEngine(sample_results, kem_sizes, sig_sizes)
        tradeoffs = engine.analyze_tradeoffs()
        
        assert not tradeoffs.empty
        assert 'Security_Level' in tradeoffs.columns
        assert 'Performance_Score' in tradeoffs.columns


class TestIntegration:
    """Integration tests for complete workflow."""
    
    def test_full_analysis_workflow(self, sample_results, sample_sizes):
        """Test complete analysis workflow."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = Path(tmpdir)
            kem_sizes, sig_sizes = sample_sizes
            
            # Generate plots
            plotter = AdvancedPlotter(output_dir)
            plotter.generate_all_advanced_plots(sample_results)
            
            # Generate statistical analysis
            analyzer = StatisticalAnalyzer(sample_results)
            analyzer.generate_statistical_report(output_dir)
            analyzer.export_analysis_to_excel(output_dir)
            
            # Generate recommendations
            engine = RecommendationEngine(sample_results, kem_sizes, sig_sizes)
            engine.generate_recommendation_report(output_dir)
            engine.export_recommendations_to_excel(output_dir)
            
            # Verify outputs exist
            assert (output_dir / 'statistical_analysis_report.txt').exists()
            assert (output_dir / 'statistical_analysis.xlsx').exists()
            assert (output_dir / 'recommendation_report.txt').exists()
            assert (output_dir / 'recommendations.xlsx').exists()
            
            # Verify plots exist
            plots_dir = output_dir / 'plots'
            assert (plots_dir / 'kem_vs_dsa_comparison.png').exists()
            assert (plots_dir / 'security_level_comparison.png').exists()
            assert (plots_dir / 'memory_heatmap.png').exists()


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
