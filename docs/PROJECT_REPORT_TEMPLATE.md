# Performance Analysis of NIST Post-Quantum Cryptography Standards: ML-KEM and ML-DSA

**Bachelor Graduation Project**  
**[Abdelrahman Adel Abdelkader Ali]**  
**[Arab Open University]**  
**[Date]**

---

## Abstract

This project presents a comprehensive performance analysis of the NIST-standardized post-quantum cryptographic algorithms: ML-KEM (Module-Lattice-Based Key-Encapsulation Mechanism, FIPS 203) and ML-DSA (Module-Lattice-Based Digital Signature Algorithm, FIPS 204). Through systematic benchmarking across multiple security levels, we evaluate key generation, encapsulation/decapsulation, signing, and verification operations. Our results provide empirical data on latency, throughput, memory consumption, and artifact sizes, offering practical insights for organizations planning post-quantum cryptography migration.

**Keywords:** Post-Quantum Cryptography, ML-KEM, Kyber, ML-DSA, Dilithium, Performance Benchmarking, NIST Standards

---

## 1. Introduction

### 1.1 Background

The advent of large-scale quantum computers poses an existential threat to current public-key cryptography systems. Shor's algorithm can efficiently break RSA, DSA, and elliptic curve cryptography (ECC), which underpin most of today's secure communications. In response, the National Institute of Standards and Technology (NIST) initiated a Post-Quantum Cryptography (PQC) standardization process in 2016.

In August 2024, NIST published the first three PQC standards:
- **FIPS 203**: ML-KEM (based on CRYSTALS-Kyber)
- **FIPS 204**: ML-DSA (based on CRYSTALS-Dilithium)
- **FIPS 205**: SLH-DSA (based on SPHINCS+)

### 1.2 Motivation

While these algorithms provide quantum resistance, their performance characteristics differ significantly from classical cryptography. Organizations need empirical data to:
- Assess performance impact of PQC migration
- Select appropriate parameter sets for different use cases
- Plan infrastructure upgrades
- Optimize deployment strategies

### 1.3 Research Questions

1. How do ML-KEM parameter sets (512, 768, 1024) compare in terms of latency and throughput?
2. What are the performance trade-offs between ML-DSA security levels (44, 65, 87)?
3. How do key and artifact sizes impact network protocols and storage?
4. What are the memory requirements for PQC operations?

### 1.4 Scope and Limitations

**Scope:**
- ML-KEM-512, ML-KEM-768, ML-KEM-1024
- ML-DSA-44, ML-DSA-65, ML-DSA-87
- Software implementation (liboqs)
- Single-threaded performance

**Limitations:**
- Hardware-specific results (see Section 3.1)
- No network protocol integration testing
- No side-channel analysis
- Reference implementation (not optimized for specific CPUs)

---

## 2. Background and Related Work

### 2.1 Post-Quantum Cryptography

#### 2.1.1 Quantum Threat Timeline
- **2019**: Google demonstrates quantum supremacy (53 qubits)
- **2023**: IBM unveils 433-qubit Osprey processor
- **Estimates**: Cryptographically relevant quantum computers within 10-30 years

#### 2.1.2 NIST PQC Competition
- **2016**: Call for proposals (82 submissions)
- **2020**: Round 3 finalists announced
- **2022**: Winners selected
- **2024**: Standards published

### 2.2 Lattice-Based Cryptography

Both ML-KEM and ML-DSA are based on the hardness of lattice problems:
- **Learning With Errors (LWE)**
- **Module-LWE (M-LWE)** - structured variant used in ML-KEM/ML-DSA

**Advantages:**
- Strong security proofs
- Efficient implementations
- Resistance to known quantum attacks

### 2.3 ML-KEM (Kyber)

**Key Encapsulation Mechanism** - Used for establishing shared secrets (e.g., TLS handshakes)

| Parameter Set | NIST Level | Public Key | Secret Key | Ciphertext |
|--------------|------------|------------|------------|------------|
| ML-KEM-512   | 1          | 800 B      | 1,632 B    | 768 B      |
| ML-KEM-768   | 3          | 1,184 B    | 2,400 B    | 1,088 B    |
| ML-KEM-1024  | 5          | 1,568 B    | 3,168 B    | 1,568 B    |

**Security:** Based on M-LWE problem in module rank 2, 3, or 4.

### 2.4 ML-DSA (Dilithium)

**Digital Signature Algorithm** - Used for authentication and integrity

| Parameter Set | NIST Level | Public Key | Secret Key | Signature  |
|--------------|------------|------------|------------|------------|
| ML-DSA-44    | 2          | 1,312 B    | 2,560 B    | 2,420 B    |
| ML-DSA-65    | 3          | 1,952 B    | 4,032 B    | 3,309 B    |
| ML-DSA-87    | 5          | 2,592 B    | 4,896 B    | 4,627 B    |

**Security:** Based on M-LWE and M-SIS (Short Integer Solution) problems.

### 2.5 Related Work

- **[Cite relevant papers on PQC benchmarking]**
- **[Cite liboqs performance studies]**
- **[Cite TLS/protocol integration studies]**

---

## 3. Methodology

### 3.1 Experimental Setup

#### 3.1.1 Hardware
- **CPU**: [Your CPU model and frequency]
- **Cores**: [Physical/Logical cores]
- **RAM**: [Total RAM]
- **OS**: [Windows/Linux version]

#### 3.1.2 Software
- **liboqs**: v0.10.0 (or latest)
- **Python**: 3.10+
- **Compiler**: GCC 11.4 / MSVC 19.x
- **Optimization**: -O3 / Release mode

### 3.2 Benchmark Design

#### 3.2.1 Metrics
1. **Latency**: Median time per operation (microseconds)
2. **Throughput**: Operations per second
3. **Memory**: Peak heap usage (KB)
4. **Size**: Key, ciphertext, signature sizes (bytes)

#### 3.2.2 Measurement Protocol
- **Warm-up**: 100 iterations (discarded)
- **Measurement**: 1,000 iterations
- **Timing**: `time.perf_counter()` (nanosecond precision)
- **Statistics**: Median, mean, std dev, P95, P99

#### 3.2.3 Controlled Variables
- Single-threaded execution
- No background processes
- Fixed CPU frequency (if possible)
- Same test data for all runs

### 3.3 Operations Tested

#### ML-KEM
1. **KeyGen**: Generate public/secret key pair
2. **Encapsulation**: Generate shared secret + ciphertext
3. **Decapsulation**: Recover shared secret from ciphertext

#### ML-DSA
1. **KeyGen**: Generate signing/verification key pair
2. **Sign**: Sign 1KB message
3. **Verify**: Verify signature

---

## 4. Results

### 4.1 ML-KEM Performance

#### 4.1.1 Latency Comparison

| Algorithm    | KeyGen (μs) | Encap (μs) | Decap (μs) |
|-------------|-------------|------------|------------|
| ML-KEM-512  | [Your data] | [...]      | [...]      |
| ML-KEM-768  | [Your data] | [...]      | [...]      |
| ML-KEM-1024 | [Your data] | [...]      | [...]      |

**[Insert bar chart: kem_latency.png]**

#### 4.1.2 Throughput

| Algorithm    | KeyGen (ops/s) | Encap (ops/s) | Decap (ops/s) |
|-------------|----------------|---------------|---------------|
| ML-KEM-512  | [Your data]    | [...]         | [...]         |
| ML-KEM-768  | [Your data]    | [...]         | [...]         |
| ML-KEM-1024 | [Your data]    | [...]         | [...]         |

#### 4.1.3 Memory Usage

**[Insert chart: memory_usage.png]**

### 4.2 ML-DSA Performance

#### 4.2.1 Latency Comparison

| Algorithm  | KeyGen (μs) | Sign (μs) | Verify (μs) |
|-----------|-------------|-----------|-------------|
| ML-DSA-44 | [Your data] | [...]     | [...]       |
| ML-DSA-65 | [Your data] | [...]     | [...]       |
| ML-DSA-87 | [Your data] | [...]     | [...]       |

**[Insert bar chart: signature_latency.png]**

#### 4.2.2 Throughput

**[Insert chart: throughput.png]**

### 4.3 Size Comparison

**[Insert chart: key_sizes.png]**

#### 4.3.1 ML-KEM vs RSA-2048
- Public key: ~1.2 KB (ML-KEM-768) vs 294 B (RSA)
- Ciphertext: ~1.1 KB vs 256 B

#### 4.3.2 ML-DSA vs ECDSA-P256
- Public key: ~1.9 KB (ML-DSA-65) vs 64 B (ECDSA)
- Signature: ~3.3 KB vs 64 B

---

## 5. Discussion

### 5.1 Performance Analysis

#### 5.1.1 ML-KEM Findings
- **KeyGen**: [Discuss relative speeds]
- **Encap/Decap**: [Discuss asymmetry if any]
- **Security vs Performance**: Level 1 vs Level 5 trade-offs

#### 5.1.2 ML-DSA Findings
- **Sign vs Verify**: [Discuss cost asymmetry]
- **Comparison to RSA/ECDSA**: [Discuss relative performance]

### 5.2 Practical Implications

#### 5.2.1 TLS Handshakes
- Increased handshake size due to larger keys/certs
- Latency impact: [Estimate based on your data]
- Recommendation: Hybrid mode (X25519+ML-KEM-768)

#### 5.2.2 Code Signing
- Larger signature files
- Slower verification (but still acceptable)
- Storage impact for large-scale deployments

#### 5.2.3 IoT and Embedded Systems
- ML-KEM-512 suitable for constrained devices
- Memory requirements may be challenging
- Consider hardware acceleration

### 5.3 Recommendations

| Use Case              | Recommended Algorithm | Rationale                          |
|----------------------|----------------------|-----------------------------------|
| TLS (web servers)    | ML-KEM-768           | Balance of security and performance |
| VPN                  | ML-KEM-1024          | Long-term security priority       |
| Code signing         | ML-DSA-65            | Standard security level           |
| Firmware signing     | ML-DSA-87            | Maximum security for critical systems |
| IoT devices          | ML-KEM-512           | Resource constraints              |

### 5.4 Limitations and Future Work

**Limitations:**
- Single platform testing
- Software-only (no hardware acceleration)
- No network protocol integration

**Future Work:**
- Multi-platform comparison (x86, ARM, RISC-V)
- Hardware acceleration (AVX2, AVX-512, AES-NI)
- Protocol integration (TLS 1.3, SSH, IPsec)
- Hybrid schemes (classical + PQC)
- Side-channel resistance analysis

---

## 6. Conclusion

This project provides comprehensive performance benchmarks for NIST-standardized post-quantum cryptographic algorithms ML-KEM and ML-DSA. Key findings:

1. **ML-KEM** operations are [X]× slower than ECDH but remain practical for most applications
2. **ML-DSA** signing is [X]× slower than ECDSA, but verification is comparable
3. **Artifact sizes** increase by [X]× on average, requiring protocol adjustments
4. **Memory overhead** is manageable for server/desktop but challenging for IoT

Organizations should begin PQC migration planning now, starting with hybrid deployments to ensure both quantum resistance and backward compatibility.

---

## References

1. NIST. (2024). *FIPS 203: Module-Lattice-Based Key-Encapsulation Mechanism Standard*.
2. NIST. (2024). *FIPS 204: Module-Lattice-Based Digital Signature Standard*.
3. Alagic, G., et al. (2022). *Status Report on the Third Round of the NIST Post-Quantum Cryptography Standardization Process*. NIST IR 8413.
4. Open Quantum Safe. (2024). *liboqs: C library for quantum-resistant cryptographic algorithms*. https://github.com/open-quantum-safe/liboqs
5. [Add more references from your literature review]

---

## Appendices

### Appendix A: Raw Data
[Include CSV files or link to results directory]

### Appendix B: Source Code
[Link to GitHub repository or include key code snippets]

### Appendix C: System Information
[Full system specs and configuration]

### Appendix D: Statistical Analysis
[Additional statistical tests, confidence intervals, etc.]
