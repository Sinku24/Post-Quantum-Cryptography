# Changelog

All notable changes to the PQC Benchmark Suite project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2024-10-13

### Added
- Complete benchmarking suite for ML-KEM (512, 768, 1024) and ML-DSA (44, 65, 87)
- Advanced statistical analysis with confidence intervals (95%, 99%)
- Outlier detection using IQR and Z-score methods
- Variance analysis with coefficient of variation
- Use-case specific recommendations (IoT, Server, Mobile)
- Security level trade-off analysis
- Advanced visualizations:
  - KEM vs DSA comparison plots
  - Security level analysis (4-panel)
  - Memory usage heatmaps
  - Confidence interval error bars
  - Variance analysis plots
- Comprehensive documentation:
  - ADVANCED_FEATURES.md
  - DATASET_GUIDE.md
  - PROJECT_REPORT_TEMPLATE.md
  - RESOURCES.md
  - SETUP_GUIDE.md
- Docker containerization for reproducible builds
- Automated analysis scripts (PowerShell and Bash)
- Complete test suite with pytest
- Excel and CSV export functionality
- Text-based summary reports

### Features
- Latency benchmarking (KeyGen, Encap/Decap, Sign/Verify)
- Memory profiling with tracemalloc
- Throughput calculations (ops/sec)
- Key and signature size measurements
- Statistical rigor with multiple iterations
- Publication-ready plots with matplotlib/seaborn
- Multi-format exports (CSV, Excel, TXT, PNG)

### Technical Details
- Python 3.8+ support
- liboqs 0.11.0+ integration
- Docker Ubuntu 22.04 base image
- Comprehensive dependency management
- Modular architecture for easy extension

## [0.2.0] - 2024-10-12

### Added
- Statistical analysis module
- Recommendation engine
- Advanced plotting capabilities
- Excel report generation

### Changed
- Improved benchmark accuracy with warmup iterations
- Enhanced memory profiling
- Better error handling

## [0.1.0] - 2024-10-09

### Added
- Initial project structure
- Basic KEM and signature benchmarking
- Simple visualization with matplotlib
- CSV export functionality
- Docker support
- Basic documentation

### Features
- ML-KEM-512, ML-KEM-768, ML-KEM-1024 benchmarks
- ML-DSA-44, ML-DSA-65, ML-DSA-87 benchmarks
- Latency and memory measurements
- Basic plots (latency, throughput, sizes)

---

## Future Releases

### [1.1.0] - Planned
- [ ] Add SLH-DSA (SPHINCS+) benchmarks
- [ ] Add Falcon signature scheme
- [ ] Interactive Plotly visualizations
- [ ] JSON export format
- [ ] LaTeX table generation for thesis
- [ ] Comparison with classical algorithms (RSA, ECDSA)
- [ ] Hardware optimization detection (AVX2, AVX-512)
- [ ] Energy consumption metrics
- [ ] Parallel benchmarking support
- [ ] Web dashboard for results viewing

### [2.0.0] - Future
- [ ] Real-world protocol integration (TLS, SSH)
- [ ] Network latency simulation
- [ ] Hybrid cryptography benchmarks
- [ ] Multi-platform support (ARM, RISC-V)
- [ ] Continuous benchmarking CI/CD
- [ ] Public benchmark database
- [ ] API for programmatic access
- [ ] Plugin system for custom algorithms

---

## Version History

- **v1.0.0** (2024-10-13): Full-featured release with advanced analytics
- **v0.2.0** (2024-10-12): Added statistical analysis and recommendations
- **v0.1.0** (2024-10-09): Initial release with basic benchmarking

---

## Notes

### Breaking Changes
None in v1.0.0 (first stable release)

### Deprecations
None

### Security
No known security vulnerabilities. Using official liboqs library implementations.

### Performance
- Benchmarks run with 1000 iterations by default
- Warmup period of 100 iterations
- Median used as primary metric to reduce outlier impact
- Memory profiling adds ~5-10% overhead

### Compatibility
- Python: 3.8, 3.9, 3.10, 3.11, 3.12
- liboqs: 0.11.0+
- Operating Systems: Linux (Ubuntu 22.04+), Windows (via WSL2), macOS (via Docker)

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on:
- Reporting bugs
- Suggesting enhancements
- Submitting pull requests
- Code style and testing requirements

## License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.
