# Advanced Features Guide

This document describes the advanced analysis and visualization features added to the PQC Benchmark Suite.

## Table of Contents
1. [Advanced Visualizations](#advanced-visualizations)
2. [Statistical Analysis](#statistical-analysis)
3. [Algorithm Recommendations](#algorithm-recommendations)
4. [Use Case Scenarios](#use-case-scenarios)

---

## Advanced Visualizations

### 1. KEM vs DSA Comparison
**File**: `plots/kem_vs_dsa_comparison.png`

Side-by-side comparison of ML-KEM and ML-DSA operations across security levels.
- Compares KeyGen, Encapsulation/Sign, and Decapsulation/Verify
- Shows performance differences between KEM and DSA at each security level
- Useful for understanding relative performance characteristics

### 2. Security Level Analysis
**File**: `plots/security_level_comparison.png`

Comprehensive analysis of performance vs security level trade-offs:
- **Latency vs Security Level**: How latency scales with security
- **Throughput vs Security Level**: Performance degradation at higher levels
- **Memory vs Security Level**: Resource requirements
- **Trade-off Scatter Plot**: Latency vs Memory with security level as bubble size

### 3. Memory Usage Heatmap
**File**: `plots/memory_heatmap.png`

Color-coded heatmap showing memory consumption:
- Rows: Algorithms (ML-KEM-512, ML-KEM-768, etc.)
- Columns: Operations (KeyGen, Encapsulation, etc.)
- Color intensity: Memory usage (KB)
- Quickly identify memory-intensive operations

### 4. Confidence Intervals
**File**: `plots/confidence_intervals.png`

Performance measurements with 95% confidence intervals:
- Error bars show measurement uncertainty
- Helps assess reliability of benchmark results
- Separate plots for KEM and DSA operations
- Useful for academic papers and statistical rigor

### 5. Variance Analysis
**File**: `plots/variance_analysis.png`

Four-panel analysis of performance variability:
- **Coefficient of Variation**: Relative variability (lower is better)
- **Standard Deviation**: Absolute variability
- **Mean vs Std Dev Scatter**: Correlation between latency and variability
- **Box Plot**: Distribution and outlier detection

---

## Statistical Analysis

### Output Files
- `statistical_analysis_report.txt`: Human-readable text report
- `statistical_analysis.xlsx`: Excel workbook with multiple sheets

### Features

#### 1. Confidence Intervals
Calculates 95% and 99% confidence intervals for all measurements:
```
Algorithm         Operation    Mean     CI_Lower  CI_Upper  Margin
ML-KEM-512       KeyGen       45.2     44.8      45.6      0.4
ML-KEM-768       KeyGen       78.3     77.8      78.8      0.5
```

#### 2. Outlier Detection
Two methods for identifying anomalous measurements:
- **IQR Method**: Interquartile range (1.5 × IQR rule)
- **Z-Score Method**: Standard deviations from mean (|z| > 3)

#### 3. Variance Analysis
Comprehensive variability metrics:
- **Coefficient of Variation (CV)**: Normalized variability
- **Relative Standard Deviation (RSD)**: Std dev / mean
- **Range Percentage**: (Max - Min) / Mean × 100
- **Stability Rating**: High/Medium/Low based on CV

#### 4. Algorithm Comparisons
Side-by-side comparison for each operation:
- Sorted by median latency (fastest first)
- Includes throughput and memory
- Shows slowdown factor relative to fastest

---

## Algorithm Recommendations

### Output Files
- `recommendation_report.txt`: Detailed recommendations
- `recommendations.xlsx`: Excel with use-case matrix

### Use Case Recommendations

#### 1. IoT / Embedded Devices
**Priority**: Low memory, small key sizes, acceptable latency

**Recommended**:
- **KEM**: ML-KEM-512
  - Smallest memory footprint
  - Fastest key generation
  - Compact public keys (~800 bytes)
  
- **DSA**: ML-DSA-44
  - Smallest signatures (~2.4 KB)
  - Low memory usage
  - Fast signing

**Use Cases**:
- Sensor networks
- Smart home devices
- Wearables
- Battery-powered devices

#### 2. Server / Data Center
**Priority**: High throughput, low latency, memory not critical

**Recommended**:
- **KEM**: ML-KEM-768 or ML-KEM-1024
  - Maximum throughput
  - Handles high connection rates
  - Sufficient security for most applications
  
- **DSA**: ML-DSA-65
  - Balanced performance
  - High signing throughput
  - Suitable for web servers

**Use Cases**:
- TLS servers
- API gateways
- Load balancers
- Cloud services

#### 3. Mobile Devices
**Priority**: Balanced latency and memory, battery efficiency

**Recommended**:
- **KEM**: ML-KEM-768
  - Good balance of security and performance
  - Moderate memory usage
  - Acceptable latency for user experience
  
- **DSA**: ML-DSA-65
  - Fast verification (important for mobile)
  - Reasonable signature sizes
  - Good battery efficiency

**Use Cases**:
- Mobile apps
- Secure messaging
- Mobile wallets
- App authentication

### Security Level Recommendations

#### NIST Level 1 (ML-KEM-512)
**When to use**:
- Short-term data protection (< 5 years)
- High-volume, low-value transactions
- Resource-constrained environments
- Applications where performance is critical

**Security**: Equivalent to AES-128

#### NIST Level 3 (ML-KEM-768, ML-DSA-65)
**When to use** (RECOMMENDED DEFAULT):
- General-purpose applications
- Medium to long-term protection (5-20 years)
- Web services and APIs
- Standard enterprise applications

**Security**: Equivalent to AES-192

#### NIST Level 5 (ML-KEM-1024, ML-DSA-87)
**When to use**:
- High-security applications (government, military, finance)
- Long-term data protection (20+ years)
- Legal documents and contracts
- Future-proofing against cryptanalysis advances

**Security**: Equivalent to AES-256

---

## Trade-off Analysis

### Performance vs Security
The benchmark suite provides detailed trade-off analysis:

```
Security Level    Algorithm      Latency    Throughput    Memory
1                ML-KEM-512     45 μs      22,000/s      128 KB
3                ML-KEM-768     78 μs      12,800/s      192 KB
5                ML-KEM-1024    132 μs     7,600/s       256 KB
```

**Key Insights**:
- **2.9x latency increase** from Level 1 to Level 5
- **2.9x throughput decrease** from Level 1 to Level 5
- **2x memory increase** from Level 1 to Level 5
- **Diminishing returns**: Level 3 offers best balance

### Size vs Performance
Key and signature sizes impact:
- **Network bandwidth**: Larger keys = more data transfer
- **Storage**: Certificate and key storage requirements
- **Latency**: Serialization/deserialization overhead

```
Algorithm      Public Key    Secret Key    Ciphertext/Sig
ML-KEM-512     800 B         1632 B        768 B
ML-KEM-768     1184 B        2400 B        1088 B
ML-KEM-1024    1568 B        3168 B        1568 B

ML-DSA-44      1312 B        2560 B        2420 B
ML-DSA-65      1952 B        4032 B        3309 B
ML-DSA-87      2592 B        4896 B        4627 B
```

---

## Using the Analysis Features

### Running Full Analysis
```bash
# Run benchmark with all analysis features
docker run -v ${PWD}/results:/app/results pqc-benchmark

# Output includes:
# - Standard plots (latency, throughput, sizes)
# - Advanced plots (comparisons, heatmaps, CI)
# - Statistical analysis report
# - Algorithm recommendations
```

### Interpreting Results

#### 1. For Academic Papers
Use these outputs:
- Confidence interval plots (shows statistical rigor)
- Variance analysis (demonstrates measurement quality)
- Comparison tables (standardized format)
- Trade-off analysis (security vs performance)

#### 2. For System Design
Focus on:
- Use case recommendations (matches your requirements)
- Security level analysis (right level for your needs)
- Memory heatmaps (resource planning)
- Throughput comparisons (capacity planning)

#### 3. For Performance Optimization
Examine:
- Variance analysis (identify unstable operations)
- Outlier detection (find anomalies)
- Algorithm comparisons (choose fastest for your operation)
- Trade-off scatter plots (optimize multiple metrics)

---

## Integration with Report

### Recommended Sections for Thesis

#### Results Section
1. **Performance Benchmarks**
   - Include: `kem_latency.png`, `signature_latency.png`
   - Include: Comparison tables from `statistical_analysis.xlsx`

2. **Statistical Analysis**
   - Include: `confidence_intervals.png`
   - Include: Variance analysis table
   - Discuss measurement reliability

3. **Comparative Analysis**
   - Include: `kem_vs_dsa_comparison.png`
   - Include: `security_level_comparison.png`
   - Discuss trade-offs

#### Discussion Section
1. **Algorithm Selection Guidelines**
   - Reference recommendation report
   - Discuss use-case scenarios
   - Provide decision matrix

2. **Security-Performance Trade-offs**
   - Include trade-off analysis table
   - Discuss when to use each security level
   - Cost-benefit analysis

3. **Practical Implications**
   - Memory requirements for different platforms
   - Throughput requirements for different workloads
   - Real-world deployment considerations

---

## Related Work Comparison

To compare with other papers:

1. **Extract key metrics** from published papers
2. **Normalize** to same hardware/conditions (if possible)
3. **Create comparison table**:

```
Study              Algorithm    Platform    Latency    Throughput
This Work         ML-KEM-768   Intel i7    78 μs      12,800/s
Paper A (2023)    Kyber768     Intel i5    95 μs      10,500/s
Paper B (2024)    ML-KEM-768   ARM A72     145 μs     6,900/s
```

4. **Discuss differences**:
   - Hardware variations
   - Implementation differences
   - Measurement methodology
   - Optimization techniques

---

## Future Enhancements

Potential additions:
- [ ] Interactive Plotly/Dash dashboard
- [ ] Multi-threaded performance benchmarks
- [ ] Hybrid scheme analysis (classical + PQC)
- [ ] Real-world scenario simulations (TLS handshake)
- [ ] Cross-platform comparisons (x86 vs ARM)
- [ ] Power consumption analysis
- [ ] Side-channel resistance testing

---

## References

- NIST FIPS 203: Module-Lattice-Based Key-Encapsulation Mechanism Standard
- NIST FIPS 204: Module-Lattice-Based Digital Signature Standard
- liboqs Documentation: https://github.com/open-quantum-safe/liboqs
- Statistical Analysis Best Practices for Benchmarking
