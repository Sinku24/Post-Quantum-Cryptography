# Limitations and Future Work

This document discusses the current limitations of the PQC Benchmark Suite and outlines directions for future research and development.

---

## Table of Contents
1. [Current Limitations](#current-limitations)
2. [Threats to Validity](#threats-to-validity)
3. [Future Work](#future-work)
4. [Research Opportunities](#research-opportunities)

---

## Current Limitations

### 1. Algorithm Coverage

#### Limitation
**Current**: Only ML-KEM and ML-DSA (lattice-based algorithms)  
**Missing**: Other NIST-standardized and candidate algorithms

**Impact**: 
- Incomplete picture of PQC landscape
- Cannot compare different cryptographic approaches (lattice vs. hash-based vs. code-based)

**Affected Use Cases**:
- Users needing hash-based signatures (SLH-DSA/SPHINCS+)
- Code-based KEM evaluation (Classic McEliece)
- Alternative lattice schemes (Falcon)

**Mitigation**:
- Focus on most widely adopted algorithms (ML-KEM, ML-DSA)
- Framework designed for easy extension to new algorithms
- See [Future Work](#future-work) for planned additions

---

### 2. Platform Specificity

#### Limitation
**Current**: x86-64 architecture only (via Docker on Ubuntu 22.04)  
**Missing**: ARM, RISC-V, embedded platforms

**Impact**:
- Results may not generalize to other platforms
- No embedded/IoT-specific benchmarks
- Missing mobile device performance data

**Affected Use Cases**:
- IoT deployments (ARM Cortex-M)
- Mobile applications (ARM64)
- Edge computing (various architectures)

**Justification**:
- x86-64 represents majority of server/desktop deployments
- Enables reproducible Docker-based benchmarking
- Complementary to existing embedded benchmarks (PQM4)

**Mitigation**:
- Document platform specifications clearly
- Recommend PQM4 for embedded benchmarks
- Future work: Multi-platform support

---

### 3. Performance Metrics

#### Limitation
**Current**: Latency, throughput, memory, key/signature sizes  
**Missing**: Energy consumption, cache behavior, CPU-specific optimizations

**Impact**:
- Incomplete performance picture for battery-powered devices
- No insight into cache efficiency
- Cannot evaluate hardware acceleration benefits

**Affected Use Cases**:
- Mobile devices (battery life critical)
- Data centers (energy costs)
- High-performance computing (cache optimization)

**Justification**:
- Core metrics sufficient for most deployment decisions
- Energy measurement requires specialized hardware
- Cache profiling is platform-specific

**Mitigation**:
- Focus on most actionable metrics
- Document methodology for adding new metrics
- Future work: Energy profiling on supported platforms

---

### 4. Network Simulation

#### Limitation
**Current**: Standalone algorithm benchmarks only  
**Missing**: Real-world protocol integration (TLS, SSH, VPN)

**Impact**:
- Cannot measure end-to-end latency in protocols
- No network overhead analysis
- Missing handshake performance data

**Affected Use Cases**:
- Web servers (TLS handshakes)
- Remote access (SSH)
- VPN deployments

**Justification**:
- Provides baseline algorithm performance
- Protocol-level benchmarks exist (Sikeridis et al.)
- Focuses on algorithm characteristics, not protocol overhead

**Mitigation**:
- Clearly scope as algorithm-level benchmarks
- Reference protocol-level studies
- Future work: TLS/SSH integration

---

### 5. Statistical Analysis

#### Limitation
**Current**: Confidence intervals, outlier detection, variance analysis  
**Missing**: Advanced statistical tests (ANOVA, regression), distribution fitting

**Impact**:
- Cannot formally compare multiple algorithms statistically
- No predictive modeling
- Limited distribution characterization

**Affected Use Cases**:
- Academic papers requiring formal statistical tests
- Predictive performance modeling
- Extreme value analysis

**Justification**:
- Current analysis sufficient for practical decision-making
- Confidence intervals provide uncertainty quantification
- Avoids over-complicating for target audience

**Mitigation**:
- Provide raw data for custom analysis
- Document statistical methodology
- Future work: Advanced statistical tests

---

### 6. Workload Diversity

#### Limitation
**Current**: Synthetic benchmarks with fixed iteration counts  
**Missing**: Real-world workload traces, variable load patterns

**Impact**:
- May not reflect actual usage patterns
- No burst/spike handling evaluation
- Missing long-running stability tests

**Affected Use Cases**:
- Production systems with variable load
- Stress testing scenarios
- Long-term reliability assessment

**Justification**:
- Synthetic benchmarks provide controlled, reproducible results
- Focuses on algorithm characteristics, not system behavior
- Real-world traces are application-specific

**Mitigation**:
- Use configurable iteration counts
- Recommend load testing in target environment
- Future work: Workload simulation

---

### 7. Side-Channel Resistance

#### Limitation
**Current**: No side-channel attack testing  
**Missing**: Timing attack evaluation, power analysis, fault injection

**Impact**:
- Cannot verify constant-time implementation
- No power consumption profiling
- Missing fault resistance assessment

**Affected Use Cases**:
- High-security deployments
- Embedded systems (physical access)
- Smartcards and secure elements

**Justification**:
- Relies on liboqs constant-time implementations
- Side-channel testing requires specialized equipment
- Focus on performance, not security validation

**Mitigation**:
- Use vetted libraries (liboqs, PQClean)
- Document reliance on library security properties
- Recommend dedicated side-channel testing for critical deployments

---

### 8. Compiler and Optimization Variations

#### Limitation
**Current**: Single compiler configuration (GCC/Clang in Docker)  
**Missing**: Multiple compiler versions, optimization levels, flags

**Impact**:
- Results may vary with different compilers
- No optimization sensitivity analysis
- Missing compiler-specific optimizations (AVX2, AVX-512)

**Affected Use Cases**:
- Performance tuning
- Compiler selection decisions
- Hardware-specific optimizations

**Justification**:
- Uses standard compiler configuration
- Focuses on algorithm comparison, not compiler tuning
- Reduces complexity and improves reproducibility

**Mitigation**:
- Document compiler version and flags
- Use Docker for consistent environment
- Future work: Compiler comparison study

---

## Threats to Validity

### Internal Validity

#### 1. Measurement Overhead
**Threat**: Profiling tools (tracemalloc) add overhead  
**Impact**: Memory measurements may be inflated  
**Mitigation**: 
- Document overhead (~5-10%)
- Use same methodology for all algorithms (relative comparison valid)
- Disable profiling for latency measurements

#### 2. Docker Virtualization
**Threat**: Docker adds performance overhead  
**Impact**: Absolute latency may be higher than native  
**Mitigation**:
- Use Docker for reproducibility, not absolute performance
- Relative comparisons remain valid
- Document Docker version and configuration

#### 3. System Noise
**Threat**: Background processes affect measurements  
**Impact**: Variance in timing measurements  
**Mitigation**:
- Use median instead of mean (robust to outliers)
- Multiple iterations (1000 by default)
- Outlier detection and removal

### External Validity

#### 1. Platform Generalization
**Threat**: Results may not generalize to other platforms  
**Impact**: Different performance on ARM, embedded, etc.  
**Mitigation**:
- Clearly document platform (x86-64, Ubuntu 22.04)
- Recommend platform-specific benchmarks for other architectures
- Focus on relative comparisons (more generalizable)

#### 2. Workload Generalization
**Threat**: Synthetic benchmarks may not reflect real usage  
**Impact**: Production performance may differ  
**Mitigation**:
- Use standard benchmark methodology
- Provide configurable parameters
- Recommend validation in target environment

#### 3. Time Sensitivity
**Threat**: Results may become outdated as implementations improve  
**Impact**: Future optimizations may change performance  
**Mitigation**:
- Document library versions (liboqs 0.11.0+)
- Reproducible methodology for re-benchmarking
- Recommend periodic re-evaluation

### Construct Validity

#### 1. Metric Selection
**Threat**: Chosen metrics may not capture all relevant aspects  
**Impact**: Important performance factors may be missed  
**Mitigation**:
- Select metrics based on literature review
- Cover multiple dimensions (latency, memory, throughput, size)
- Document metric selection rationale

#### 2. Security Level Equivalence
**Threat**: NIST security levels are approximations  
**Impact**: "Equivalent" algorithms may have different actual security  
**Mitigation**:
- Use NIST-defined security levels
- Acknowledge approximation in documentation
- Focus on standardized algorithms

### Conclusion Validity

#### 1. Statistical Power
**Threat**: Insufficient iterations for statistical significance  
**Impact**: Confidence intervals may be too wide  
**Mitigation**:
- Use 1000 iterations by default (configurable)
- Calculate and report confidence intervals
- Provide guidance on iteration count selection

#### 2. Multiple Comparisons
**Threat**: Comparing many algorithms increases false positive risk  
**Impact**: Some "significant" differences may be spurious  
**Mitigation**:
- Focus on practical significance (effect size)
- Use conservative confidence levels (95%, 99%)
- Avoid over-interpreting small differences

---

## Future Work

### Short-Term (3-6 months)

#### 1. Additional Algorithms

**Priority**: High  
**Effort**: Medium

**Algorithms to Add**:
- **SLH-DSA (SPHINCS+)**: NIST-standardized hash-based signatures
- **Falcon**: Compact lattice-based signatures
- **Classic McEliece**: Code-based KEM (large keys)

**Benefits**:
- Complete NIST standardized suite
- Compare different cryptographic approaches
- Provide alternatives for specific use cases

**Implementation**:
- Extend benchmarking framework
- Add to visualization and analysis
- Update recommendations

---

#### 2. Classical Crypto Baseline

**Priority**: High  
**Effort**: Low

**Algorithms to Add**:
- RSA-2048, RSA-3072, RSA-4096
- ECDSA P-256, P-384, P-521
- ECDH (various curves)

**Benefits**:
- Quantify PQC overhead
- Support migration decisions
- Validate PQC performance claims

**Implementation**:
- Use Python cryptography library
- Add to comparison plots
- Calculate overhead percentages

---

#### 3. JSON Export Format

**Priority**: Medium  
**Effort**: Low

**Features**:
- Machine-readable results
- API integration support
- Custom analysis tools

**Benefits**:
- Easier integration with other tools
- Programmatic access to results
- Support for custom visualizations

**Implementation**:
- Add JSON export to ReportGenerator
- Include metadata (system info, parameters)
- Validate against JSON schema

---

#### 4. LaTeX Table Generation

**Priority**: Medium  
**Effort**: Low

**Features**:
- Publication-ready tables
- Configurable formatting
- Multiple table styles

**Benefits**:
- Direct inclusion in thesis/papers
- Professional formatting
- Time savings

**Implementation**:
- Add LaTeX export option
- Support booktabs style
- Include caption and label generation

---

### Medium-Term (6-12 months)

#### 5. Multi-Platform Support

**Priority**: High  
**Effort**: High

**Platforms to Add**:
- ARM64 (Raspberry Pi, mobile)
- ARM Cortex-M (embedded)
- RISC-V (emerging)
- Windows native (without WSL)
- macOS (Apple Silicon)

**Benefits**:
- Broader applicability
- Platform-specific insights
- Mobile/IoT use cases

**Implementation**:
- Multi-architecture Docker images
- Platform detection and reporting
- Cross-platform CI/CD

---

#### 6. Energy Consumption Metrics

**Priority**: Medium  
**Effort**: High

**Metrics to Add**:
- Energy per operation (Joules)
- Power consumption (Watts)
- Battery life impact

**Benefits**:
- Mobile device deployment
- Data center cost analysis
- Sustainability assessment

**Implementation**:
- RAPL (Intel) / PowerAPI integration
- Battery profiling on mobile
- Energy-aware recommendations

---

#### 7. TLS/SSH Integration

**Priority**: Medium  
**Effort**: High

**Protocols to Benchmark**:
- TLS 1.3 handshake
- SSH key exchange
- VPN tunnel establishment

**Benefits**:
- End-to-end performance
- Real-world protocol overhead
- Deployment validation

**Implementation**:
- Use OQS-OpenSSL/OpenSSH
- Measure handshake latency
- Network overhead analysis

---

#### 8. Interactive Visualizations

**Priority**: Medium  
**Effort**: Medium

**Features**:
- Plotly-based interactive plots
- Web dashboard
- Drill-down capabilities
- Export to various formats

**Benefits**:
- Better data exploration
- Presentation-friendly
- Shareable results

**Implementation**:
- Replace matplotlib with Plotly
- Create Flask/Streamlit dashboard
- Add filtering and zooming

---

### Long-Term (12+ months)

#### 9. Continuous Benchmarking

**Priority**: Medium  
**Effort**: High

**Features**:
- Automated nightly benchmarks
- Performance regression detection
- Historical trend analysis
- Public results database

**Benefits**:
- Track performance over time
- Detect regressions early
- Community contribution

**Implementation**:
- GitHub Actions CI/CD
- Results database (PostgreSQL)
- Web interface for browsing

---

#### 10. Hardware Acceleration

**Priority**: Low  
**Effort**: High

**Accelerators to Evaluate**:
- AVX2/AVX-512 (Intel)
- NEON (ARM)
- GPU acceleration
- FPGA implementations

**Benefits**:
- Maximum performance
- Hardware selection guidance
- Cost-benefit analysis

**Implementation**:
- Detect CPU features
- Benchmark optimized implementations
- Compare with software-only

---

#### 11. Formal Verification

**Priority**: Low  
**Effort**: Very High

**Features**:
- Prove correctness of implementations
- Verify constant-time properties
- Side-channel resistance proofs

**Benefits**:
- Highest security assurance
- Academic contribution
- Critical system deployment

**Implementation**:
- Use Cryptol/SAW
- Formal methods tools
- Collaborate with verification experts

---

#### 12. Machine Learning Analysis

**Priority**: Low  
**Effort**: Medium

**Features**:
- Predictive performance modeling
- Anomaly detection
- Automated recommendation tuning

**Benefits**:
- Predict performance on new platforms
- Detect unusual behavior
- Optimize recommendations

**Implementation**:
- Collect large dataset
- Train regression models
- Integrate into recommendation engine

---

## Research Opportunities

### 1. Hybrid Cryptography Optimization

**Research Question**: What is the optimal combination of classical and PQC algorithms?

**Approach**:
- Benchmark various hybrid schemes
- Analyze security-performance trade-offs
- Develop optimization framework

**Expected Contribution**: Guidelines for hybrid scheme selection

---

### 2. Adaptive Algorithm Selection

**Research Question**: Can we automatically select the best PQC algorithm based on context?

**Approach**:
- Machine learning on benchmark data
- Context-aware recommendation system
- Runtime algorithm switching

**Expected Contribution**: Intelligent crypto-agility framework

---

### 3. PQC in Resource-Constrained Environments

**Research Question**: How can we optimize PQC for IoT/embedded devices?

**Approach**:
- Benchmark on ARM Cortex-M
- Evaluate memory-time trade-offs
- Develop lightweight implementations

**Expected Contribution**: IoT-optimized PQC recommendations

---

### 4. Long-Term Performance Evolution

**Research Question**: How does PQC performance improve over time?

**Approach**:
- Continuous benchmarking over years
- Track implementation optimizations
- Analyze improvement trends

**Expected Contribution**: Performance evolution study

---

### 5. Real-World Deployment Case Studies

**Research Question**: What are the practical challenges of PQC deployment?

**Approach**:
- Partner with organizations
- Monitor production deployments
- Document lessons learned

**Expected Contribution**: Deployment best practices guide

---

### 6. Quantum-Safe Migration Strategies

**Research Question**: What is the most effective migration path from classical to PQC?

**Approach**:
- Simulate different migration strategies
- Analyze costs and risks
- Develop decision framework

**Expected Contribution**: Evidence-based migration methodology

---

## Community Contributions Welcome

We welcome contributions in the following areas:

### Code Contributions
- [ ] Additional algorithm implementations
- [ ] New visualization types
- [ ] Performance optimizations
- [ ] Bug fixes and improvements

### Documentation
- [ ] Use case examples
- [ ] Tutorial videos
- [ ] Translation to other languages
- [ ] FAQ expansion

### Research
- [ ] Reproduce results on different platforms
- [ ] Extend to new algorithms
- [ ] Validate recommendations
- [ ] Publish comparative studies

### Testing
- [ ] Test on various platforms
- [ ] Report issues and bugs
- [ ] Suggest improvements
- [ ] Validate results

---

## Conclusion

### Summary of Limitations

**Major Limitations**:
1. Limited algorithm coverage (ML-KEM, ML-DSA only)
2. Single platform (x86-64)
3. No protocol-level benchmarks
4. No energy consumption metrics

**Acceptable Trade-offs**:
- Focus on most important algorithms
- Reproducible Docker environment
- Comprehensive statistical analysis
- Practical use-case recommendations

### Validation of Approach

**Despite limitations, this work is valuable because**:
- ✅ Covers NIST-standardized algorithms (most widely adopted)
- ✅ Provides statistical rigor (confidence intervals, variance analysis)
- ✅ Offers actionable recommendations (use-case specific)
- ✅ Fully reproducible (Docker, open-source)
- ✅ Extensible framework (easy to add algorithms, metrics)

### Future Directions

**Immediate priorities**:
1. Add SLH-DSA, Falcon (complete NIST suite)
2. Add classical crypto baseline (quantify overhead)
3. Improve export formats (JSON, LaTeX)

**Long-term vision**:
- Comprehensive multi-platform PQC benchmark suite
- Continuous benchmarking with public database
- Community-driven development and validation

**The foundation is solid. The future is bright.**

---

## How to Contribute

Interested in addressing these limitations or pursuing research opportunities?

1. **Fork the repository**: https://github.com/yourusername/pqc-benchmark
2. **Open an issue**: Discuss your proposed contribution
3. **Submit a pull request**: Implement and test your changes
4. **Join the community**: Mailing list, Discord, etc.

**Together, we can build the most comprehensive PQC benchmark suite.**

---

## References

For related work addressing some of these limitations:

- **PQM4**: Embedded platform benchmarks
- **Sikeridis et al.**: TLS protocol benchmarks
- **SUPERCOP**: Multi-platform, multi-algorithm benchmarks
- **OQS Profiling**: Broader algorithm coverage

This work complements existing efforts and fills important gaps in PQC benchmarking.
