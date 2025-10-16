# PQC Benchmarking Suite: ML-KEM & ML-DSA

A comprehensive benchmarking framework for NIST-standardized Post-Quantum Cryptography algorithms: **ML-KEM (Kyber)** and **ML-DSA (Dilithium)**.

## 📋 Project Overview

This bachelor graduation project provides reproducible performance benchmarks comparing:
- **ML-KEM-512, ML-KEM-768, ML-KEM-1024** (FIPS 203 - Key Encapsulation)
- **ML-DSA-44, ML-DSA-65, ML-DSA-87** (FIPS 204 - Digital Signatures)

### Metrics Measured
- **Latency**: Keygen, Encapsulation/Decapsulation, Sign/Verify (microseconds)
- **Memory**: Peak RAM usage per operation (KB)
- **Size**: Public key, secret key, ciphertext, signature sizes (bytes)
- **Throughput**: Operations per second
- **Battery Consumption**: Energy per operation, operations per battery ⭐ NEW
- **Cost Analysis**: Data center energy costs, annual consumption ⭐ NEW
- **Statistical Analysis**: Confidence intervals, variance, outlier detection
- **Recommendations**: Use-case specific algorithm selection

## 🎯 Project Goals

1. Compare security levels (NIST Level 1, 3, 5) vs performance trade-offs
2. Generate reproducible datasets (CSV format)
3. Visualize results with publication-ready plots
4. Provide baseline for future PQC integration decisions

## 🏗️ Architecture

```
pqc-benchmark/
├── src/
│   ├── benchmarks/
│   │   ├── kem_benchmark.py      # ML-KEM benchmarking
│   │   ├── signature_benchmark.py # ML-DSA benchmarking
│   │   └── utils.py              # Timing & memory utilities
│   ├── visualization/
│   │   ├── plotter.py            # Standard charts
│   │   ├── advanced_plotter.py   # Advanced visualizations
│   │   └── report_generator.py   # Summary tables
│   ├── analysis/
│   │   ├── statistical_analysis.py # CI, variance, outliers
│   │   └── recommendations.py    # Use-case recommendations
│   ├── dashboard/
│   │   └── streamlit_app.py      # Interactive web dashboard ⭐ NEW
│   └── main.py                   # CLI entry point
├── results/                      # Generated outputs
│   ├── *.csv                     # Raw benchmark data
│   ├── *.xlsx                    # Excel reports
│   ├── *.txt                     # Text summaries
│   └── plots/                    # All visualizations
├── docs/                         # Technical documentation
│   ├── ADVANCED_FEATURES.md      # Advanced features guide
│   └── PROJECT_REPORT_TEMPLATE.md
├── tests/                        # Unit tests
├── launch_dashboard.bat          # Windows dashboard launcher ⭐ NEW
├── launch_dashboard.sh           # Linux/Mac dashboard launcher ⭐ NEW
├── DASHBOARD_GUIDE.md            # Dashboard documentation ⭐ NEW
├── requirements.txt
└── README.md
```

## 🚀 Quick Start

### Prerequisites
- **Python 3.8+**
- **liboqs** (Open Quantum Safe library)
- **Windows 10/11** (WSL2 recommended for liboqs) or **Linux**

### Installation

#### Option 1: Windows with WSL2 (Recommended)
```bash
# Install WSL2 Ubuntu
wsl --install

# Inside WSL2:
sudo apt update
sudo apt install -y build-essential cmake ninja-build libssl-dev python3-pip
git clone --depth 1 https://github.com/open-quantum-safe/liboqs.git
cd liboqs && mkdir build && cd build
cmake -GNinja -DCMAKE_INSTALL_PREFIX=/usr/local ..
ninja && sudo ninja install

# Install Python wrapper
pip install liboqs-python
```

#### Option 2: Native Windows (Advanced)
```powershell
# Install vcpkg
git clone https://github.com/microsoft/vcpkg.git
.\vcpkg\bootstrap-vcpkg.bat
.\vcpkg\vcpkg install liboqs:x64-windows

# Install Python dependencies
pip install -r requirements.txt
```

#### Option 3: Docker (Cross-platform)
```bash
docker build -t pqc-benchmark .
docker run -v $(pwd)/results:/app/results pqc-benchmark
```

### Run Benchmarks
```bash
# Install Python dependencies
pip install -r requirements.txt

# Run full benchmark suite (takes ~10-30 minutes)
python src/main.py --all --iterations 1000

# Run specific algorithm
python src/main.py --kem ML-KEM-768 --iterations 500
python src/main.py --signature ML-DSA-65 --iterations 500

# Generate plots
python src/main.py --visualize
```

### Interactive Dashboard ⭐ NEW

```bash
# Launch interactive web dashboard
streamlit run src/dashboard/streamlit_app.py

# Or use launcher scripts
./launch_dashboard.bat  # Windows
./launch_dashboard.sh   # Linux/Mac
```

**Dashboard Features**:
- 📊 Interactive performance visualizations
- 🔋 Battery consumption analysis
- 💰 Data center cost estimation
- 📥 Export results to CSV
- 🎯 Real-time filtering and comparison

See `DASHBOARD_GUIDE.md` for full documentation.

## 📊 Expected Outputs

### CSV Files (in `results/`)
- `kem_benchmark_YYYYMMDD_HHMMSS.csv`
- `signature_benchmark_YYYYMMDD_HHMMSS.csv`
- `comparison_summary.csv`

### Plots (in `results/plots/`)
- Keygen/Encap/Decap latency comparison
- Sign/Verify latency comparison
- Key/signature size comparison
- Memory usage comparison
- Throughput bar charts

## 🔬 Methodology

### Timing
- **Warm-up**: 100 iterations discarded
- **Measurement**: Median of 1000 iterations (configurable)
- **Clock**: `time.perf_counter()` for nanosecond precision

### Memory
- `tracemalloc` for Python heap tracking
- Peak memory delta per operation

### Statistical Analysis
- Median, mean, std deviation, min/max
- 95th percentile latency

## 📚 References

- **FIPS 203**: ML-KEM (Module-Lattice-Based Key-Encapsulation Mechanism)
- **FIPS 204**: ML-DSA (Module-Lattice-Based Digital Signature Algorithm)
- **liboqs**: https://github.com/open-quantum-safe/liboqs
- **NIST PQC**: https://csrc.nist.gov/projects/post-quantum-cryptography

## 🎓 Academic Use

This project is designed for:
- Bachelor/Master thesis in cryptography or cybersecurity
- Comparative analysis papers
- PQC migration planning

### Suggested Report Sections
1. **Introduction**: Quantum threat, NIST standardization
2. **Background**: Lattice-based crypto, ML-KEM/ML-DSA overview
3. **Methodology**: Benchmark design, environment, metrics
4. **Results**: Tables and plots with analysis
5. **Discussion**: Trade-offs, recommendations for use cases
6. **Conclusion**: Key findings, future work

## 📝 License

MIT License - Free for academic and commercial use.

## 👤 Author

**Bachelor Graduation Project**  
Arab Open University  
2024-2025

## 🔧 Troubleshooting

### Common Issues

#### 1. liboqs Installation Fails
**Problem**: `liboqs-python` installation fails or library not found.

**Solution**:
```bash
# Verify liboqs is installed
ldconfig -p | grep liboqs

# If missing, rebuild liboqs
cd liboqs && mkdir build && cd build
cmake -GNinja -DCMAKE_INSTALL_PREFIX=/usr/local ..
ninja && sudo ninja install
sudo ldconfig
```

#### 2. Docker Build Fails
**Problem**: Network timeouts or CMakeLists.txt not found.

**Solution**:
```bash
# Verify liboqs-main directory structure
ls -la liboqs-main/liboqs-main/CMakeLists.txt

# Rebuild with no cache
docker build --no-cache -t pqc-benchmark .
```

#### 3. Memory Errors During Benchmarks
**Problem**: Out of memory or system slowdown.

**Solution**:
```bash
# Reduce iterations
python src/main.py benchmark --iterations 100

# Or increase Docker memory limit
docker run -m 4g -v $(pwd)/results:/app/results pqc-benchmark
```

#### 4. Empty Results Directory
**Problem**: No plots or CSV files generated.

**Solution**:
```bash
# Check Docker volume mounting
docker run -v ${PWD}/results:/app/results pqc-benchmark ls /app/results

# Verify permissions
chmod -R 755 results/
```

#### 5. Import Errors
**Problem**: `ModuleNotFoundError` for oqs or other packages.

**Solution**:
```bash
# Verify all dependencies installed
pip install -r requirements.txt
pip install liboqs-python

# Check Python path
export PYTHONPATH=/app:$PYTHONPATH
```

### Performance Tips

- **Faster benchmarks**: Use `--iterations 100` for quick tests
- **Specific algorithms**: Use `--kem-only` or `--sig-only` flags
- **Parallel execution**: Run KEM and DSA benchmarks separately in parallel
- **Clean results**: Delete old results before new runs to avoid confusion

## 🤝 Contributing

Issues and pull requests welcome for:
- Additional algorithms (SLH-DSA, Classic McEliece)
- Platform-specific optimizations
- Visualization improvements
