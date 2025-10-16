# PQC Resources and References

Comprehensive list of resources for your graduation project research and implementation.

---

## Official NIST Standards

### Published Standards (2024)
- **FIPS 203**: ML-KEM (Module-Lattice-Based Key-Encapsulation Mechanism)
  - https://csrc.nist.gov/pubs/fips/203/final
  - Based on CRYSTALS-Kyber
  
- **FIPS 204**: ML-DSA (Module-Lattice-Based Digital Signature Algorithm)
  - https://csrc.nist.gov/pubs/fips/204/final
  - Based on CRYSTALS-Dilithium
  
- **FIPS 205**: SLH-DSA (Stateless Hash-Based Digital Signature Algorithm)
  - https://csrc.nist.gov/pubs/fips/205/final
  - Based on SPHINCS+

### NIST PQC Project
- **Main Page**: https://csrc.nist.gov/projects/post-quantum-cryptography
- **Status Reports**: https://csrc.nist.gov/publications/detail/nistir/8413/final
- **Round 4 Candidates**: https://csrc.nist.gov/projects/post-quantum-cryptography/round-4-submissions

---

## Implementation Libraries

### Open Quantum Safe (OQS)
Primary library used in this project.

- **liboqs** (C library)
  - GitHub: https://github.com/open-quantum-safe/liboqs
  - Documentation: https://openquantumsafe.org/liboqs/
  - Algorithms: All NIST finalists + candidates
  
- **liboqs-python** (Python wrapper)
  - GitHub: https://github.com/open-quantum-safe/liboqs-python
  - PyPI: `pip install liboqs-python`
  
- **oqs-provider** (OpenSSL 3 provider)
  - GitHub: https://github.com/open-quantum-safe/oqs-provider
  - Enables PQC in OpenSSL-based applications
  
- **OQS Demos**
  - GitHub: https://github.com/open-quantum-safe/oqs-demos
  - Docker containers for TLS, SSH, VPN with PQC

### Other Implementations

- **PQClean**
  - GitHub: https://github.com/pqclean/pqclean
  - Clean, portable reference implementations
  - Good for code review and learning
  
- **CIRCL** (Cloudflare Interoperable Reusable Cryptographic Library)
  - GitHub: https://github.com/cloudflare/circl
  - Go implementation
  - Production-ready
  
- **PQM4** (PQC for ARM Cortex-M4)
  - GitHub: https://github.com/mupq/pqm4
  - Embedded/IoT implementations
  - Benchmarking framework for microcontrollers

---

## Academic Papers

### Original Algorithm Papers

**CRYSTALS-Kyber (ML-KEM)**
- Bos, J., et al. (2018). "CRYSTALS-Kyber: A CCA-secure module-lattice-based KEM"
- https://pq-crystals.org/kyber/

**CRYSTALS-Dilithium (ML-DSA)**
- Ducas, L., et al. (2018). "CRYSTALS-Dilithium: A lattice-based digital signature scheme"
- https://pq-crystals.org/dilithium/

### Benchmarking Studies

- Kannwischer, M. J., et al. (2019). "PQM4: Testing and Benchmarking NIST PQC on ARM Cortex-M4"
- Sikeridis, D., et al. (2020). "Post-Quantum Authentication in TLS 1.3"
- Crockett, E., et al. (2019). "Prototyping post-quantum and hybrid key exchange and authentication in TLS and SSH"

### Survey Papers

- Bernstein, D. J., & Lange, T. (2017). "Post-quantum cryptography"
- Alagic, G., et al. (2020). "Status Report on the Second Round of the NIST Post-Quantum Cryptography Standardization Process"

---

## Educational Resources

### Tutorials and Courses

- **NIST PQC Standardization Webinars**
  - https://csrc.nist.gov/projects/post-quantum-cryptography/workshops-and-timeline
  
- **Coursera: Quantum Cryptography**
  - https://www.coursera.org/learn/quantum-cryptography
  
- **Introduction to Post-Quantum Cryptography** (book)
  - By Daniel J. Bernstein, Johannes Buchmann, Erik Dahmen
  - https://pqcrypto.org/

### Blog Posts and Articles

- **Cloudflare Blog: Post-Quantum Cryptography**
  - https://blog.cloudflare.com/tag/post-quantum/
  
- **Google Security Blog: CECPQ2**
  - https://security.googleblog.com/2018/12/a-quantum-resistant-kem-for-tls.html
  
- **Microsoft Research: Post-Quantum TLS**
  - https://www.microsoft.com/en-us/research/project/post-quantum-tls/

---

## Tools and Utilities

### Benchmarking

- **SUPERCOP** (System for Unified Performance Evaluation Related to Cryptographic Operations and Primitives)
  - https://bench.cr.yp.to/supercop.html
  
- **eBACS** (ECRYPT Benchmarking of Cryptographic Systems)
  - https://bench.cr.yp.to/

### Testing

- **KAT (Known Answer Tests)**
  - Included in NIST submissions
  - Available in PQClean and liboqs
  
- **Valgrind** (memory leak detection)
  - https://valgrind.org/

### Network Analysis

- **Wireshark** (with PQC dissectors)
  - https://www.wireshark.org/
  
- **TShark** (command-line packet analyzer)
  - Part of Wireshark package

---

## Migration Guides

### NIST Guidelines

- **SP 800-208**: Recommendation for Stateful Hash-Based Signature Schemes
- **SP 800-186**: Recommendations for Discrete Logarithm-based Cryptography (transition guide)

### Industry Guides

- **CISA PQC Roadmap**
  - https://www.cisa.gov/quantum
  
- **BSI (German Federal Office for Information Security)**
  - https://www.bsi.bund.de/EN/Topics/Cryptography/Post-Quantum-Cryptography/post-quantum-cryptography_node.html
  
- **ANSSI (French Cybersecurity Agency)**
  - https://www.ssi.gouv.fr/en/publication/position-paper-on-quantum-key-distribution/

---

## Community and Forums

### Mailing Lists

- **NIST PQC Forum**
  - https://csrc.nist.gov/projects/post-quantum-cryptography/email-list
  
- **IETF TLS Working Group**
  - https://datatracker.ietf.org/wg/tls/about/

### GitHub Organizations

- **Open Quantum Safe**: https://github.com/open-quantum-safe
- **PQClean**: https://github.com/pqclean
- **NIST PQC**: https://csrc.nist.gov/projects/post-quantum-cryptography

### Conferences

- **PQCrypto** (International Conference on Post-Quantum Cryptography)
  - https://pqcrypto.org/
  
- **NIST PQC Workshops**
  - Annual workshops with presentations and discussions
  
- **Real World Crypto**
  - https://rwc.iacr.org/

---

## Datasets (for Reference)

### Side-Channel Analysis

- **ASCAD** (ANSSI SCA Database)
  - https://github.com/ANSSI-FR/ASCAD
  - AES side-channel traces (methodology reference)
  
- **ChipWhisperer Tutorials**
  - https://github.com/newaetech/chipwhisperer-jupyter
  - Power analysis tutorials

### Network Traces

**Note**: Public PQC network traces are rare. You'll generate your own.

- **CAIDA Datasets** (for traffic patterns, not PQC-specific)
  - https://www.caida.org/catalog/datasets/

---

## Software Versions (Recommended)

For reproducibility, document these versions in your thesis:

```
liboqs: v0.10.0 or later
liboqs-python: v0.10.0 or later
Python: 3.8+
OpenSSL: 3.0+ (for oqs-provider)
GCC: 11.4+ or Clang 14+
CMake: 3.20+
```

Check versions:
```bash
# liboqs
python -c "import oqs; print(oqs.oqs_version())"

# Python
python --version

# OpenSSL
openssl version

# GCC
gcc --version
```

---

## Citation Examples

### BibTeX Entries

```bibtex
@techreport{NIST-FIPS-203,
  title = {{FIPS 203: Module-Lattice-Based Key-Encapsulation Mechanism Standard}},
  author = {{National Institute of Standards and Technology}},
  year = {2024},
  institution = {U.S. Department of Commerce},
  url = {https://csrc.nist.gov/pubs/fips/203/final}
}

@misc{liboqs,
  title = {{liboqs: C library for quantum-resistant cryptographic algorithms}},
  author = {{Open Quantum Safe Project}},
  year = {2024},
  url = {https://github.com/open-quantum-safe/liboqs}
}

@inproceedings{kyber,
  title = {{CRYSTALS-Kyber: A CCA-secure module-lattice-based KEM}},
  author = {Bos, Joppe and Ducas, L{\'e}o and Kiltz, Eike and Lepoint, Tancr{\`e}de and Lyubashevsky, Vadim and Schanck, John M and Schwabe, Peter and Seiler, Gregor and Stehl{\'e}, Damien},
  booktitle = {2018 IEEE European Symposium on Security and Privacy (EuroS\&P)},
  pages = {353--367},
  year = {2018},
  organization = {IEEE}
}
```

---

## Staying Updated

PQC is rapidly evolving. Stay current:

1. **Subscribe to NIST PQC mailing list**
2. **Follow Open Quantum Safe on GitHub**
3. **Monitor IETF drafts**: https://datatracker.ietf.org/
4. **Check for algorithm updates**: NIST may publish errata or clarifications

---

## Contact and Support

### Project-Specific Issues
- Open issue on your project's GitHub repository

### liboqs Issues
- GitHub Issues: https://github.com/open-quantum-safe/liboqs/issues
- Discussions: https://github.com/open-quantum-safe/liboqs/discussions

### Academic Questions
- Consult your thesis advisor
- NIST PQC Forum for standardization questions
- Cryptography Stack Exchange: https://crypto.stackexchange.com/

---

## Recommended Reading Order

For your literature review:

1. **Start**: NIST PQC project overview
2. **Background**: Lattice-based cryptography introduction
3. **Algorithms**: CRYSTALS-Kyber and Dilithium papers
4. **Standards**: FIPS 203 and 204 (skim technical details)
5. **Implementation**: liboqs documentation
6. **Benchmarking**: PQM4 and related papers
7. **Migration**: Industry guides and roadmaps

---

## License Information

- **NIST Standards**: Public domain (U.S. government work)
- **liboqs**: MIT License
- **CRYSTALS algorithms**: Public domain
- **This project**: MIT License (see LICENSE file)

---

## Acknowledgments

When writing your thesis, consider acknowledging:
- NIST PQC standardization effort
- Open Quantum Safe project
- Original algorithm authors
- Your university and advisor
- Any funding sources

---

**Last Updated**: 2025-10-08  
**Maintained by**: [Your Name]  
**Project**: PQC Benchmark Suite for Bachelor Thesis
