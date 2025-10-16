# PQC Benchmark Suite - Enhancement Summary

## What's New

### 1. Advanced Visualizations (`src/visualization/advanced_plotter.py`)
- **KEM vs DSA Comparison**: Side-by-side performance charts
- **Security Level Analysis**: Performance vs security trade-offs (4 plots)
- **Memory Heatmap**: Color-coded memory usage matrix
- **Confidence Intervals**: 95% CI with error bars
- **Variance Analysis**: CV, std dev, outlier detection (4 plots)

### 2. Statistical Analysis (`src/analysis/statistical_analysis.py`)
- **Confidence Intervals**: 95% and 99% CI calculations
- **Outlier Detection**: IQR and Z-score methods
- **Variance Analysis**: CV, RSD, stability ratings
- **Algorithm Comparisons**: Ranked by performance
- **Exports**: Text report + Excel workbook

### 3. Recommendations (`src/analysis/recommendations.py`)
- **Use Case Recommendations**:
  - IoT/Embedded: ML-KEM-512, ML-DSA-44
  - Server: ML-KEM-768/1024, ML-DSA-65
  - Mobile: ML-KEM-768, ML-DSA-65
- **Security Level Guide**: When to use Level 1/3/5
- **Trade-off Analysis**: Security vs performance matrix
- **Exports**: Text report + Excel workbook

## Running the Enhanced Suite

```bash
# Rebuild Docker image
docker build -t pqc-benchmark .

# Run full benchmark with all features
docker run -v ${PWD}/results:/app/results pqc-benchmark
```

## Output Files

**Standard**:
- `benchmark_results_*.csv`, `benchmark_report_*.xlsx`
- Standard plots: latency, throughput, sizes

**New**:
- `statistical_analysis.xlsx` - CI, variance, comparisons
- `recommendations.xlsx` - Use-case matrix
- `statistical_analysis_report.txt`
- `recommendation_report.txt`
- Advanced plots: 5 new visualization types

## For Your Thesis

**Use these sections**:
1. **Results**: Include confidence interval plots, comparison tables
2. **Discussion**: Reference recommendation report for algorithm selection
3. **Trade-offs**: Use security level analysis charts
4. **Related Work**: Compare with statistical analysis tables

See `docs/ADVANCED_FEATURES.md` for detailed guide.

## Dependencies Added
- `scipy>=1.11.0` (for statistical calculations)

## Next Steps
1. Run full benchmark to generate all outputs
2. Review `recommendation_report.txt` for use-case guidance
3. Insert plots from `results/plots/` into thesis
4. Use Excel files for appendix tables
