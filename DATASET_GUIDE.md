# Dataset Guide - PQC Benchmark Project

## Overview

This project **generates its own datasets** through benchmarking. You do not need to download external datasets. This guide explains what data is produced, how it's structured, and how to use it for your thesis.

---

## Generated Datasets

### 1. Benchmark Results CSV

**File**: `results/benchmark_results_YYYYMMDD_HHMMSS.csv`

**Description**: Raw benchmark measurements for all algorithms and operations.

**Columns**:
- `Algorithm`: ML-KEM-512, ML-KEM-768, ML-KEM-1024, ML-DSA-44, ML-DSA-65, ML-DSA-87
- `Operation`: KeyGen, Encapsulation, Decapsulation, Sign, Verify
- `Iterations`: Number of measurement iterations
- `Median (μs)`: Median latency in microseconds
- `Mean (μs)`: Average latency
- `Std Dev (μs)`: Standard deviation
- `Min (μs)`: Minimum observed latency
- `Max (μs)`: Maximum observed latency
- `P95 (μs)`: 95th percentile latency
- `P99 (μs)`: 99th percentile latency
- `Memory (KB)`: Peak memory usage
- `Ops/sec`: Throughput (operations per second)
- `public_key_bytes`: Size of public key
- `secret_key_bytes`: Size of secret key
- `ciphertext_bytes` / `signature_bytes`: Size of ciphertext or signature

**Example Row**:
```csv
ML-KEM-768,KeyGen,1000,45.23,46.12,3.45,42.10,58.90,51.20,54.30,12.5,22100,1184,2400,1088
```

**Usage**:
- Import into Excel/Python for analysis
- Generate custom plots
- Include in thesis appendix
- Compare with literature values

---

### 2. Excel Report

**File**: `results/benchmark_report_YYYYMMDD_HHMMSS.xlsx`

**Sheets**:
1. **All Results**: Combined data for all algorithms
2. **ML-KEM**: KEM-specific results
3. **ML-DSA**: Signature-specific results
4. **ML-KEM Sizes**: Key and ciphertext sizes
5. **ML-DSA Sizes**: Key and signature sizes
6. **System Info**: Hardware/software configuration

**Usage**:
- Quick overview of results
- Copy tables directly into thesis
- Share with advisors

---

### 3. Comparison Tables

**File**: `results/comparison_table_YYYYMMDD_HHMMSS.csv`

**Description**: Pivot tables for easy algorithm comparison.

**Sheets**:
- **Latency (μs)**: Algorithms × Operations matrix
- **Throughput (ops/sec)**: Performance comparison

**Example**:
```
Algorithm      | KeyGen | Encap  | Decap
---------------|--------|--------|-------
ML-KEM-512     | 35.2   | 42.1   | 38.5
ML-KEM-768     | 52.3   | 61.8   | 56.2
ML-KEM-1024    | 78.4   | 89.3   | 82.1
```

**Usage**:
- Direct inclusion in thesis tables
- Quick performance comparison
- Identify trends across security levels

---

### 4. Summary Text Report

**File**: `results/summary_YYYYMMDD_HHMMSS.txt`

**Description**: Human-readable summary of all benchmarks.

**Format**:
```
================================================================================
BENCHMARK SUMMARY
================================================================================

ML-KEM-512
--------------------------------------------------------------------------------
Operation            Median          Mean            Ops/sec         Memory
--------------------------------------------------------------------------------
KeyGen               35.24 μs        36.12 μs        28,368          8.2 KB
Encapsulation        42.15 μs        43.01 μs        23,721          9.5 KB
Decapsulation        38.56 μs        39.22 μs        25,934          8.8 KB
```

**Usage**:
- Quick reference during writing
- Include in thesis appendix
- Share in presentations

---

## Visualization Outputs

All plots are saved in `results/plots/` as high-resolution PNG (300 DPI).

### 1. KEM Latency Comparison
**File**: `kem_latency.png`

**Shows**: Grouped bar chart of KeyGen/Encap/Decap times for all ML-KEM variants.

**Use in thesis**: Section on ML-KEM performance analysis.

### 2. Signature Latency Comparison
**File**: `signature_latency.png`

**Shows**: Grouped bar chart of KeyGen/Sign/Verify times for all ML-DSA variants.

**Use in thesis**: Section on ML-DSA performance analysis.

### 3. Key Sizes
**File**: `key_sizes.png`

**Shows**: Side-by-side comparison of public key, secret key, and artifact sizes.

**Use in thesis**: Discussion of storage/bandwidth implications.

### 4. Throughput Comparison
**File**: `throughput.png`

**Shows**: Operations per second for all algorithms and operations.

**Use in thesis**: Performance comparison section.

### 5. Memory Usage
**File**: `memory_usage.png`

**Shows**: Peak memory consumption per operation.

**Use in thesis**: Resource requirements analysis.

---

## Data Collection Best Practices

### 1. Multiple Runs
Run benchmarks 3-5 times and average results to account for system variance:

```bash
python src/main.py benchmark --iterations 1000 --output results/run1
python src/main.py benchmark --iterations 1000 --output results/run2
python src/main.py benchmark --iterations 1000 --output results/run3
```

### 2. Controlled Environment
- Close unnecessary applications
- Disable background updates
- Use AC power (laptops)
- Consistent CPU frequency

### 3. Iteration Count
- **Quick test**: 100 iterations (~1 minute)
- **Standard**: 1,000 iterations (~10 minutes)
- **Publication quality**: 5,000-10,000 iterations (~1 hour)

### 4. Documentation
Record in your thesis:
- Date and time of benchmarks
- System configuration (CPU, RAM, OS)
- Software versions (liboqs, Python, compiler)
- Any anomalies or interruptions

---

## Using Data in Your Thesis

### Tables
1. Open `benchmark_report_*.xlsx`
2. Copy relevant sheet to your document
3. Format according to thesis style guide
4. Add caption: "Table X: Performance comparison of ML-KEM algorithms"

### Figures
1. Use PNG files from `results/plots/`
2. Insert into thesis document
3. Add caption: "Figure X: Latency comparison of ML-KEM operations"
4. Reference in text: "As shown in Figure X, ML-KEM-512 demonstrates..."

### Statistical Analysis
Use the CSV files for advanced analysis:

```python
import pandas as pd
import scipy.stats as stats

df = pd.read_csv('results/benchmark_results_*.csv')

# T-test between ML-KEM-512 and ML-KEM-768
kem512 = df[(df['Algorithm'] == 'ML-KEM-512') & (df['Operation'] == 'KeyGen')]['Median (μs)']
kem768 = df[(df['Algorithm'] == 'ML-KEM-768') & (df['Operation'] == 'KeyGen')]['Median (μs)']

t_stat, p_value = stats.ttest_ind(kem512, kem768)
print(f"T-statistic: {t_stat}, P-value: {p_value}")
```

---

## Comparison with Literature

### Expected Ranges (Reference Implementation)

**ML-KEM (typical x86-64 CPU)**:
- KeyGen: 20-100 μs
- Encap: 30-120 μs
- Decap: 30-120 μs

**ML-DSA**:
- KeyGen: 50-200 μs
- Sign: 100-500 μs
- Verify: 50-200 μs

**Note**: Actual values depend heavily on CPU architecture, compiler optimizations, and implementation.

### Citing Your Data
In your thesis:
> "Our benchmarks on [CPU model] show ML-KEM-768 key generation takes X μs (median, n=1000), consistent with the range reported in [reference]."

---

## Archiving Data

### For Thesis Submission
1. Create `thesis_data/` directory
2. Copy final benchmark CSVs
3. Copy all plots
4. Include system info file
5. Add README explaining contents
6. Zip and include with thesis submission

### For Reproducibility
1. Document exact commands used
2. Note liboqs version and commit hash
3. Save system info output
4. Include in thesis appendix or supplementary materials

---

## Troubleshooting Data Quality

### High Variance
**Symptom**: Large std dev, wide min-max range

**Solutions**:
- Increase iterations
- Close background apps
- Fix CPU frequency
- Run during off-peak hours

### Outliers
**Symptom**: P99 >> P95, max >> median

**Solutions**:
- Check for system interrupts (updates, antivirus)
- Increase warm-up iterations
- Use median instead of mean for reporting

### Inconsistent Results
**Symptom**: Different runs show different trends

**Solutions**:
- Ensure consistent system state
- Reboot before benchmarking
- Check thermal throttling
- Verify no background processes

---

## Advanced Analysis Ideas

### 1. Security Level vs Performance
Plot latency against NIST security level to show trade-off curve.

### 2. Operation Asymmetry
Compare Encap vs Decap, Sign vs Verify to discuss protocol design implications.

### 3. Scalability Analysis
Run with different iteration counts to show measurement stability.

### 4. Cross-Platform Comparison
If you have access to multiple systems, compare x86 vs ARM.

### 5. Compiler Optimization Impact
Benchmark with different optimization flags (-O2 vs -O3) if building from source.

---

## Questions for Your Advisor

Before finalizing data collection:
1. How many iterations are sufficient for thesis quality?
2. Should I include raw data in appendix or just summaries?
3. Are there specific comparisons you want to see?
4. Do I need statistical significance tests?
5. Should I compare with classical crypto (RSA, ECDSA)?

---

## Summary

✅ **No external datasets needed** - You generate all data  
✅ **Multiple formats** - CSV, Excel, plots, text reports  
✅ **Publication-ready** - High-resolution plots, formatted tables  
✅ **Reproducible** - System info and parameters recorded  
✅ **Flexible** - Raw data available for custom analysis  

Your benchmark results ARE your dataset. Treat them with the same rigor as experimental data in any scientific study.
