"""
PQC Benchmark Suite - Main Entry Point
Command-line interface for running benchmarks and generating reports.
"""

import click
import sys
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from benchmarks import (
    benchmark_all_kem_algorithms,
    benchmark_all_signature_algorithms,
    get_kem_sizes,
    get_signature_sizes,
    get_system_info,
    KEMBenchmark,
    SignatureBenchmark,
)
from visualization import BenchmarkPlotter, ReportGenerator
from visualization.advanced_plotter import AdvancedPlotter
from visualization.energy_plotter import EnergyPlotter
from analysis import StatisticalAnalyzer, RecommendationEngine


@click.group()
def cli():
    """PQC Benchmark Suite - ML-KEM & ML-DSA Performance Analysis"""
    pass


@cli.command()
@click.option('--iterations', '-i', default=1000, help='Number of iterations per operation')
@click.option('--output', '-o', default='results', help='Output directory for results')
@click.option('--kem-only', is_flag=True, help='Benchmark only ML-KEM algorithms')
@click.option('--sig-only', is_flag=True, help='Benchmark only ML-DSA algorithms')
def benchmark(iterations, output, kem_only, sig_only):
    """Run benchmark suite."""
    output_dir = Path(output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("\n" + "="*60)
    print("PQC BENCHMARK SUITE")
    print("="*60)
    print(f"Iterations: {iterations}")
    print(f"Output: {output_dir.absolute()}")
    print("="*60 + "\n")
    
    # Print system info
    sys_info = get_system_info()
    print("System Information:")
    for key, value in sys_info.items():
        print(f"  {key}: {value}")
    print()
    
    all_results = []
    
    # Run KEM benchmarks
    if not sig_only:
        print("\n" + "#"*60)
        print("# ML-KEM (Kyber) Benchmarks")
        print("#"*60 + "\n")
        kem_results = benchmark_all_kem_algorithms(iterations)
        all_results.extend(kem_results)
    
    # Run signature benchmarks
    if not kem_only:
        print("\n" + "#"*60)
        print("# ML-DSA (Dilithium) Benchmarks")
        print("#"*60 + "\n")
        sig_results = benchmark_all_signature_algorithms(iterations)
        all_results.extend(sig_results)
    
    # Get sizes
    kem_sizes = get_kem_sizes()
    sig_sizes = get_signature_sizes()
    
    # Generate reports
    report_gen = ReportGenerator(output_dir)
    report_gen.generate_all_reports(all_results, kem_sizes, sig_sizes)
    
    # Generate plots
    plotter = BenchmarkPlotter(output_dir / 'plots')
    plotter.generate_all_plots(all_results, kem_sizes, sig_sizes)
    
    # Generate advanced plots
    advanced_plotter = AdvancedPlotter(output_dir)
    advanced_plotter.generate_all_advanced_plots(all_results)
    
    # Generate statistical analysis
    analyzer = StatisticalAnalyzer(all_results)
    analyzer.generate_statistical_report(output_dir)
    analyzer.export_analysis_to_excel(output_dir)
    
    # Generate recommendations
    recommender = RecommendationEngine(all_results, kem_sizes, sig_sizes)
    recommender.generate_recommendation_report(output_dir)
    recommender.export_recommendations_to_excel(output_dir)
    
    # Generate energy plots if data available
    energy_plotter = EnergyPlotter(output_dir)
    energy_plotter.generate_all_energy_plots(all_results)
    
    print("\n" + "="*60)
    print("✓ BENCHMARK COMPLETE")
    print("="*60)
    print(f"\nResults saved to: {output_dir.absolute()}")
    print(f"Plots saved to: {(output_dir / 'plots').absolute()}")
    print(f"\nGenerated outputs:")
    print(f"  - Benchmark results (CSV, Excel)")
    print(f"  - Standard plots (latency, throughput, sizes)")
    print(f"  - Advanced plots (comparisons, heatmaps, CI)")
    print(f"  - Energy plots (if available)")
    print(f"  - Statistical analysis report")
    print(f"  - Algorithm recommendations")


@cli.command()
@click.option('--algorithm', '-a', required=True, help='Algorithm name (e.g., Kyber768, Dilithium3)')
@click.option('--iterations', '-i', default=1000, help='Number of iterations')
@click.option('--output', '-o', default='results', help='Output directory')
def single(algorithm, iterations, output):
    """Benchmark a single algorithm."""
    output_dir = Path(output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\nBenchmarking {algorithm} with {iterations} iterations...\n")
    
    # Determine if KEM or signature
    kem_algorithms = ['Kyber512', 'Kyber768', 'Kyber1024']
    sig_algorithms = ['Dilithium2', 'Dilithium3', 'Dilithium5']
    
    if algorithm in kem_algorithms:
        benchmark = KEMBenchmark(algorithm, iterations)
        results = benchmark.benchmark_all()
        sizes = benchmark.get_sizes()
        
        # Save results
        report_gen = ReportGenerator(output_dir)
        report_gen.export_to_csv(results, f"{algorithm}_results.csv")
        
    elif algorithm in sig_algorithms:
        benchmark = SignatureBenchmark(algorithm, iterations)
        results = benchmark.benchmark_all()
        sizes = benchmark.get_sizes()
        
        # Save results
        report_gen = ReportGenerator(output_dir)
        report_gen.export_to_csv(results, f"{algorithm}_results.csv")
        
    else:
        print(f"Error: Unknown algorithm '{algorithm}'")
        print(f"Available KEM algorithms: {', '.join(kem_algorithms)}")
        print(f"Available signature algorithms: {', '.join(sig_algorithms)}")
        sys.exit(1)
    
    print(f"\n✓ Results saved to: {output_dir.absolute()}")


@cli.command()
@click.option('--input', '-i', default='results', help='Input directory with CSV results')
@click.option('--output', '-o', default='results/plots', help='Output directory for plots')
def visualize(input, output):
    """Generate plots from existing CSV results."""
    input_dir = Path(input)
    output_dir = Path(output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Find latest CSV file
    csv_files = list(input_dir.glob('benchmark_results_*.csv'))
    if not csv_files:
        print(f"Error: No benchmark results found in {input_dir}")
        sys.exit(1)
    
    latest_csv = max(csv_files, key=lambda p: p.stat().st_mtime)
    print(f"Loading results from: {latest_csv}")
    
    # Load results (simplified - would need proper deserialization)
    print("Note: For full visualization, run benchmark command with --output flag")
    print("This will automatically generate all plots.")


@cli.command()
def info():
    """Display system information."""
    sys_info = get_system_info()
    
    print("\n" + "="*60)
    print("SYSTEM INFORMATION")
    print("="*60)
    for key, value in sys_info.items():
        print(f"{key:20}: {value}")
    print("="*60 + "\n")


@cli.command()
@click.option('--iterations', '-i', default=1000, help='Number of iterations per operation')
@click.option('--output', '-o', default='results', help='Output directory for results')
def classical(iterations, output):
    """Benchmark classical cryptography (RSA, ECDSA) for comparison."""
    from benchmarks.classical_benchmark import benchmark_all_classical_algorithms
    
    output_dir = Path(output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("\n" + "="*60)
    print("CLASSICAL CRYPTOGRAPHY BENCHMARKS")
    print("="*60)
    print(f"Iterations: {iterations}")
    print(f"Output: {output_dir.absolute()}")
    print("="*60 + "\n")
    
    # Run classical benchmarks
    classical_results = benchmark_all_classical_algorithms(iterations)
    
    # Save results
    import pandas as pd
    df = pd.DataFrame(classical_results)
    csv_path = output_dir / 'classical_benchmark_results.csv'
    df.to_csv(csv_path, index=False)
    
    print(f"\n✓ Classical benchmark results saved to: {csv_path}")
    print("\nTo compare with PQC, run:")
    print("  python src/main.py compare-all --iterations", iterations)


@cli.command()
@click.option('--iterations', '-i', default=1000, help='Number of iterations per operation')
@click.option('--output', '-o', default='results', help='Output directory for results')
def compare_all(iterations, output):
    """Run both PQC and classical benchmarks for comprehensive comparison."""
    from benchmarks.classical_benchmark import benchmark_all_classical_algorithms
    
    output_dir = Path(output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("\n" + "="*60)
    print("COMPREHENSIVE BENCHMARK: PQC vs CLASSICAL")
    print("="*60)
    print(f"Iterations: {iterations}")
    print(f"Output: {output_dir.absolute()}")
    print("="*60 + "\n")
    
    # Run PQC benchmarks
    print("\n" + "#"*60)
    print("# POST-QUANTUM CRYPTOGRAPHY")
    print("#"*60 + "\n")
    
    kem_results = benchmark_all_kem_algorithms(iterations)
    sig_results = benchmark_all_signature_algorithms(iterations)
    pqc_results = kem_results + sig_results
    
    # Run classical benchmarks
    print("\n" + "#"*60)
    print("# CLASSICAL CRYPTOGRAPHY")
    print("#"*60 + "\n")
    
    classical_results = benchmark_all_classical_algorithms(iterations)
    
    # Get sizes
    kem_sizes = get_kem_sizes()
    sig_sizes = get_signature_sizes()
    
    # Generate standard reports
    report_gen = ReportGenerator(output_dir)
    report_gen.generate_all_reports(pqc_results, kem_sizes, sig_sizes)
    
    # Save classical results
    import pandas as pd
    df = pd.DataFrame(classical_results)
    df.to_csv(output_dir / 'classical_benchmark_results.csv', index=False)
    
    # Generate comparison plots
    plotter = BenchmarkPlotter(output_dir / 'plots')
    plotter.generate_all_plots(pqc_results, kem_sizes, sig_sizes)
    
    # Generate PQC vs Classical comparison
    print("\nGenerating PQC vs Classical comparison plots...")
    from visualization.pqc_vs_classical import PQCvsClassicalPlotter
    comparison_plotter = PQCvsClassicalPlotter(output_dir)
    comparison_plotter.plot_all_comparisons(pqc_results, classical_results)
    
    print("\n" + "="*60)
    print("✓ COMPREHENSIVE BENCHMARK COMPLETE")
    print("="*60)
    print(f"\nResults saved to: {output_dir.absolute()}")
    print(f"\nGenerated outputs:")
    print(f"  - PQC benchmark results")
    print(f"  - Classical benchmark results")
    print(f"  - PQC vs Classical comparison plots")
    print(f"  - Statistical analysis")
    print(f"  - Recommendations")


@cli.command()
def list_algorithms():
    """List all available algorithms."""
    print("\n" + "="*60)
    print("AVAILABLE ALGORITHMS")
    print("="*60 + "\n")
    
    print("ML-KEM (Key Encapsulation):")
    print("  - Kyber512   (ML-KEM-512, NIST Level 1)")
    print("  - Kyber768   (ML-KEM-768, NIST Level 3)")
    print("  - Kyber1024  (ML-KEM-1024, NIST Level 5)")
    
    print("\nML-DSA (Digital Signatures):")
    print("  - Dilithium2 (ML-DSA-44, NIST Level 2)")
    print("  - Dilithium3 (ML-DSA-65, NIST Level 3)")
    print("  - Dilithium5 (ML-DSA-87, NIST Level 5)")
    
    print("\nClassical (for comparison):")
    print("  - RSA-2048, RSA-3072, RSA-4096")
    print("  - ECDSA-P256, ECDSA-P384, ECDSA-P521")
    
    print("\n" + "="*60 + "\n")


@cli.command()
@click.option('--iterations', '-i', default=1000, help='Number of iterations per operation')
@click.option('--output', '-o', default='results', help='Output directory for results')
def hybrid(iterations, output):
    """Benchmark hybrid cryptography schemes (Classical + PQC)."""
    from benchmarks import benchmark_all_hybrid_schemes
    
    output_dir = Path(output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("\n" + "="*60)
    print("HYBRID CRYPTOGRAPHY BENCHMARKS")
    print("="*60)
    print(f"Iterations: {iterations}")
    print(f"Output: {output_dir.absolute()}")
    print("="*60 + "\n")
    
    # Run hybrid benchmarks
    hybrid_results = benchmark_all_hybrid_schemes(iterations)
    
    # Save results
    import pandas as pd
    df = pd.DataFrame(hybrid_results)
    csv_path = output_dir / 'hybrid_benchmark_results.csv'
    df.to_csv(csv_path, index=False)
    
    print(f"\n✓ Hybrid benchmark results saved to: {csv_path}")


@cli.command()
@click.option('--iterations', '-i', default=100, help='Number of simulation iterations')
@click.option('--output', '-o', default='results', help='Output directory for results')
def network(iterations, output):
    """Simulate network performance for TLS handshakes."""
    from benchmarks import benchmark_network_performance
    
    output_dir = Path(output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("\n" + "="*60)
    print("NETWORK PERFORMANCE SIMULATION")
    print("="*60)
    print(f"Iterations: {iterations}")
    print(f"Output: {output_dir.absolute()}")
    print("="*60 + "\n")
    
    # Load existing benchmark results
    import pandas as pd
    pqc_results = []
    classical_results = []
    
    # Try to load existing results
    pqc_csv = output_dir / 'benchmark_results_*.csv'
    classical_csv = output_dir / 'classical_benchmark_results.csv'
    
    if classical_csv.exists():
        df = pd.read_csv(classical_csv)
        classical_results = df.to_dict('records')
    
    # Run network simulation
    network_results = benchmark_network_performance(
        pqc_results=pqc_results,
        classical_results=classical_results,
        iterations=iterations
    )
    
    # Save results
    df = pd.DataFrame(network_results)
    csv_path = output_dir / 'network_simulation_results.csv'
    df.to_csv(csv_path, index=False)
    
    print(f"\n✓ Network simulation results saved to: {csv_path}")


@cli.command()
@click.option('--output', '-o', default='results', help='Output directory for results')
def quantum(output):
    """Estimate quantum resources needed to break algorithms."""
    from analysis.quantum_estimator import estimate_all_algorithms
    
    output_dir = Path(output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Load existing benchmark results
    import pandas as pd
    pqc_results = []
    classical_results = []
    hybrid_results = []
    
    # Try to load results
    classical_csv = output_dir / 'classical_benchmark_results.csv'
    hybrid_csv = output_dir / 'hybrid_benchmark_results.csv'
    
    if classical_csv.exists():
        df = pd.read_csv(classical_csv)
        classical_results = df.to_dict('records')
    
    if hybrid_csv.exists():
        df = pd.read_csv(hybrid_csv)
        hybrid_results = df.to_dict('records')
    
    # Run quantum estimation
    quantum_estimates = estimate_all_algorithms(
        pqc_results=pqc_results,
        classical_results=classical_results,
        hybrid_results=hybrid_results
    )
    
    # Save results
    import json
    estimates_data = [
        {
            'algorithm': e.algorithm,
            'security_bits': e.security_bits,
            'logical_qubits': e.logical_qubits,
            'physical_qubits': e.physical_qubits,
            'execution_time_hours': e.execution_time_hours,
            'feasibility': e.feasibility,
            'notes': e.notes
        }
        for e in quantum_estimates
    ]
    
    df = pd.DataFrame(estimates_data)
    csv_path = output_dir / 'quantum_resource_estimates.csv'
    df.to_csv(csv_path, index=False)
    
    print(f"\n✓ Quantum resource estimates saved to: {csv_path}")


@cli.command()
@click.option('--output', '-o', default='results', help='Output directory for results')
def ml_predict(output):
    """Train ML models and predict performance on different systems."""
    from analysis.ml_predictor import generate_performance_predictions
    
    output_dir = Path(output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Load existing benchmark results
    import pandas as pd
    benchmark_results = []
    
    # Try to load PQC results
    csv_files = list(output_dir.glob('benchmark_results_*.csv'))
    if csv_files:
        latest_csv = max(csv_files, key=lambda p: p.stat().st_mtime)
        df = pd.read_csv(latest_csv)
        benchmark_results = df.to_dict('records')
    
    if not benchmark_results:
        print("Error: No benchmark results found. Run 'benchmark' command first.")
        return
    
    # Get system info
    sys_info = get_system_info()
    
    # Generate predictions
    prediction_data = generate_performance_predictions(
        benchmark_results,
        sys_info,
        output_dir
    )
    
    # Save predictions
    predictions_df = pd.DataFrame([
        {
            'algorithm': alg,
            'system': pred['system'],
            'keygen_us': pred['keygen_us'],
            'operation_us': pred['operation_us']
        }
        for alg, preds in prediction_data['predictions'].items()
        for pred in preds
    ])
    
    csv_path = output_dir / 'ml_performance_predictions.csv'
    predictions_df.to_csv(csv_path, index=False)
    
    print(f"\n✓ ML predictions saved to: {csv_path}")


@cli.command()
@click.option('--port', '-p', default=5000, help='Port to run dashboard on')
@click.option('--host', '-h', default='0.0.0.0', help='Host to bind to')
def dashboard(port, host):
    """Start real-time benchmark dashboard."""
    from dashboard.app import start_dashboard
    
    print("\n" + "="*60)
    print("STARTING REAL-TIME DASHBOARD")
    print("="*60)
    print(f"Host: {host}")
    print(f"Port: {port}")
    print(f"URL: http://localhost:{port}")
    print("="*60 + "\n")
    
    start_dashboard(host=host, port=port, debug=False)


@cli.command()
def platform():
    """Display detailed platform information."""
    from benchmarks import PlatformDetector, MultiPlatformBenchmark
    
    # Detect platform
    info = PlatformDetector.print_platform_info()
    
    # Get recommendations
    mp_bench = MultiPlatformBenchmark()
    
    print("Benchmark Recommendations:")
    print(f"  Recommended iterations: {mp_bench.get_recommended_iterations()}")
    print(f"  Parallel workers: {mp_bench.get_parallel_workers()}")
    print(f"  Estimated duration (10 algorithms): {mp_bench.estimate_benchmark_duration(1000, 10):.1f} minutes")
    print()
    
    notes = mp_bench.get_platform_specific_notes()
    if notes:
        print("Platform Notes:")
        for note in notes:
            print(f"  {note}")
        print()


@cli.command()
@click.option('--iterations', '-i', default=1000, help='Number of iterations per operation')
@click.option('--output', '-o', default='results', help='Output directory for results')
def advanced_suite(iterations, output):
    """Run complete advanced benchmark suite (all features)."""
    from benchmarks import (
        benchmark_all_kem_algorithms,
        benchmark_all_signature_algorithms,
        benchmark_all_classical_algorithms,
        benchmark_all_hybrid_schemes,
        benchmark_network_performance,
        PlatformDetector
    )
    from analysis.quantum_estimator import estimate_all_algorithms
    from analysis.ml_predictor import generate_performance_predictions
    
    output_dir = Path(output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("\n" + "="*70)
    print("🚀 ADVANCED BENCHMARK SUITE - ALL FEATURES")
    print("="*70)
    print(f"Iterations: {iterations}")
    print(f"Output: {output_dir.absolute()}")
    print("="*70 + "\n")
    
    # Detect platform
    PlatformDetector.print_platform_info()
    
    # 1. PQC Benchmarks
    print("\n[1/6] Running PQC benchmarks...")
    kem_results = benchmark_all_kem_algorithms(iterations)
    sig_results = benchmark_all_signature_algorithms(iterations)
    pqc_results = kem_results + sig_results
    
    # 2. Classical Benchmarks
    print("\n[2/6] Running classical benchmarks...")
    classical_results = benchmark_all_classical_algorithms(iterations)
    
    # 3. Hybrid Benchmarks
    print("\n[3/6] Running hybrid benchmarks...")
    hybrid_results = benchmark_all_hybrid_schemes(iterations)
    
    # Convert BenchmarkResult objects to aggregated dictionaries for network simulation
    def aggregate_benchmark_results(results):
        """Aggregate BenchmarkResult objects by algorithm."""
        from dataclasses import asdict
        aggregated = {}
        
        for r in results:
            if hasattr(r, '__dataclass_fields__'):
                # BenchmarkResult object
                alg = r.algorithm
                if alg not in aggregated:
                    aggregated[alg] = {'algorithm': alg}
                
                # Add operation-specific data
                if 'keygen' in r.operation.lower():
                    aggregated[alg]['keygen_median_us'] = r.median_us
                elif 'encap' in r.operation.lower():
                    aggregated[alg]['encap_median_us'] = r.median_us
                elif 'decap' in r.operation.lower():
                    aggregated[alg]['decap_median_us'] = r.median_us
                elif 'sign' in r.operation.lower():
                    aggregated[alg]['sign_median_us'] = r.median_us
                elif 'verify' in r.operation.lower():
                    aggregated[alg]['verify_median_us'] = r.median_us
            else:
                # Already a dict
                alg = r.get('algorithm', 'Unknown')
                if alg not in aggregated:
                    aggregated[alg] = r
        
        return list(aggregated.values())
    
    pqc_dicts = aggregate_benchmark_results(pqc_results)
    classical_dicts = aggregate_benchmark_results(classical_results)
    hybrid_dicts = hybrid_results  # Already in correct format
    
    # 4. Network Simulation
    print("\n[4/6] Running network simulation...")
    network_results = benchmark_network_performance(pqc_dicts, classical_dicts, hybrid_dicts, 100)
    
    # 5. Quantum Resource Estimation
    print("\n[5/6] Estimating quantum resources...")
    quantum_estimates = estimate_all_algorithms(pqc_results, classical_results, hybrid_results)
    
    # 6. ML Performance Prediction
    print("\n[6/6] Training ML models...")
    sys_info = get_system_info()
    ml_predictions = generate_performance_predictions(pqc_results + classical_results, sys_info, output_dir)
    
    # Save all results
    import pandas as pd
    
    pd.DataFrame(pqc_results).to_csv(output_dir / 'pqc_results.csv', index=False)
    pd.DataFrame(classical_results).to_csv(output_dir / 'classical_results.csv', index=False)
    pd.DataFrame(hybrid_results).to_csv(output_dir / 'hybrid_results.csv', index=False)
    pd.DataFrame(network_results).to_csv(output_dir / 'network_results.csv', index=False)
    
    quantum_data = [{
        'algorithm': e.algorithm,
        'security_bits': e.security_bits,
        'physical_qubits': e.physical_qubits,
        'execution_time_hours': e.execution_time_hours,
        'feasibility': e.feasibility
    } for e in quantum_estimates]
    pd.DataFrame(quantum_data).to_csv(output_dir / 'quantum_estimates.csv', index=False)
    
    print("\n" + "="*70)
    print("✅ ADVANCED BENCHMARK SUITE COMPLETE")
    print("="*70)
    print(f"\nResults saved to: {output_dir.absolute()}")
    print(f"\nGenerated outputs:")
    print(f"  ✓ PQC benchmarks (ML-KEM, ML-DSA)")
    print(f"  ✓ Classical benchmarks (RSA, ECDSA)")
    print(f"  ✓ Hybrid benchmarks (Classical+PQC)")
    print(f"  ✓ Network performance simulation")
    print(f"  ✓ Quantum resource estimation")
    print(f"  ✓ ML performance predictions")
    print(f"\nTotal files: 6 CSV files + ML models")
    print("="*70 + "\n")


if __name__ == '__main__':
    cli()
