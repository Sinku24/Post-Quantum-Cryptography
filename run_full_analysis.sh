#!/bin/bash
# Full PQC Benchmark Suite with Advanced Analysis
# Run this script to execute complete benchmark with all features

set -e

echo "============================================================"
echo "PQC BENCHMARK SUITE - FULL ANALYSIS"
echo "============================================================"
echo ""

# Configuration
ITERATIONS=${1:-1000}
OUTPUT_DIR="results"

echo "Configuration:"
echo "  Iterations: $ITERATIONS"
echo "  Output: $OUTPUT_DIR"
echo ""

# Step 1: Clean previous results (optional)
read -p "Clean previous results? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Cleaning $OUTPUT_DIR..."
    rm -rf $OUTPUT_DIR/*
    echo "✓ Cleaned"
fi

# Step 2: Run benchmarks
echo ""
echo "============================================================"
echo "STEP 1: Running Benchmarks"
echo "============================================================"
python src/main.py benchmark --iterations $ITERATIONS --output $OUTPUT_DIR

# Step 3: Verify outputs
echo ""
echo "============================================================"
echo "STEP 2: Verifying Outputs"
echo "============================================================"

check_file() {
    if [ -f "$1" ]; then
        echo "✓ $1"
    else
        echo "✗ $1 (MISSING)"
    fi
}

echo ""
echo "Data Files:"
check_file "$OUTPUT_DIR/benchmark_results_*.csv"
check_file "$OUTPUT_DIR/benchmark_report_*.xlsx"
check_file "$OUTPUT_DIR/comparison_table_*.xlsx"
check_file "$OUTPUT_DIR/statistical_analysis.xlsx"
check_file "$OUTPUT_DIR/recommendations.xlsx"

echo ""
echo "Reports:"
check_file "$OUTPUT_DIR/summary_*.txt"
check_file "$OUTPUT_DIR/statistical_analysis_report.txt"
check_file "$OUTPUT_DIR/recommendation_report.txt"

echo ""
echo "Standard Plots:"
check_file "$OUTPUT_DIR/plots/kem_latency.png"
check_file "$OUTPUT_DIR/plots/signature_latency.png"
check_file "$OUTPUT_DIR/plots/key_sizes.png"
check_file "$OUTPUT_DIR/plots/throughput.png"
check_file "$OUTPUT_DIR/plots/memory_usage.png"

echo ""
echo "Advanced Plots:"
check_file "$OUTPUT_DIR/plots/kem_vs_dsa_comparison.png"
check_file "$OUTPUT_DIR/plots/security_level_comparison.png"
check_file "$OUTPUT_DIR/plots/memory_heatmap.png"
check_file "$OUTPUT_DIR/plots/confidence_intervals.png"
check_file "$OUTPUT_DIR/plots/variance_analysis.png"

# Step 4: Display summary
echo ""
echo "============================================================"
echo "STEP 3: Summary"
echo "============================================================"

if [ -f "$OUTPUT_DIR/recommendation_report.txt" ]; then
    echo ""
    echo "Quick Recommendations:"
    echo "----------------------"
    grep -A 3 "IoT / Embedded" "$OUTPUT_DIR/recommendation_report.txt" || true
    echo ""
fi

# Step 5: Next steps
echo ""
echo "============================================================"
echo "✓ ANALYSIS COMPLETE"
echo "============================================================"
echo ""
echo "Next Steps:"
echo "  1. Review outputs in: $OUTPUT_DIR/"
echo "  2. Open Excel files for detailed tables"
echo "  3. View plots in: $OUTPUT_DIR/plots/"
echo "  4. Read recommendation_report.txt for guidance"
echo "  5. Insert plots into your thesis/report"
echo ""
echo "For detailed documentation, see:"
echo "  - docs/ADVANCED_FEATURES.md"
echo "  - ENHANCEMENTS_SUMMARY.md"
echo ""
