# Quick Start Guide

Get your PQC benchmark running in 5 minutes!

## Prerequisites Check

```bash
# Check Python version (need 3.8+)
python --version

# Check if you have pip
pip --version
```

## Installation (Choose One Method)

### Method 1: WSL2 (Recommended for Windows)

```bash
# 1. Install WSL2 (PowerShell as Admin)
wsl --install

# 2. Inside WSL2, install dependencies
sudo apt update
sudo apt install -y build-essential cmake ninja-build git libssl-dev python3 python3-pip

# 3. Build liboqs
git clone --depth 1 https://github.com/open-quantum-safe/liboqs.git
cd liboqs && mkdir build && cd build
cmake -GNinja -DCMAKE_INSTALL_PREFIX=/usr/local ..
ninja && sudo ninja install && sudo ldconfig

# 4. Install Python packages
cd /mnt/d/AOU/GradProject  # Adjust to your path
pip3 install -r requirements.txt
```

### Method 2: Docker (Easiest)

```bash
# Build image
docker build -t pqc-benchmark .

# Run benchmark
docker run -v ${PWD}/results:/app/results pqc-benchmark
```

## First Run

### Test Installation
```bash
# Check if liboqs is working
python src/main.py info

# List available algorithms
python src/main.py list-algorithms
```

### Quick Test (1 minute)
```bash
# Benchmark single algorithm with 100 iterations
python src/main.py single -a Kyber512 -i 100
```

### Full Benchmark (10-30 minutes)
```bash
# Run all algorithms with 1000 iterations
python src/main.py benchmark --iterations 1000
```

## View Results

Results are saved in `results/` directory:
- **CSV files**: Raw data
- **Excel file**: Formatted report
- **plots/**: Visualization charts
- **summary.txt**: Quick overview

## Common Issues

### "ModuleNotFoundError: No module named 'oqs'"
```bash
pip install liboqs-python
```

### "Permission denied"
```bash
chmod +x src/main.py
```

### Slow performance
- Close background applications
- Ensure laptop is plugged in
- Increase iterations for more stable results

## Next Steps

1. ✅ Run quick test to verify setup
2. ✅ Run full benchmark with 1000+ iterations
3. ✅ Review generated plots and CSV files
4. ✅ Read `docs/DATASET_GUIDE.md` for thesis integration
5. ✅ Use `docs/PROJECT_REPORT_TEMPLATE.md` for writing

## Help

- **Setup issues**: See `docs/SETUP_GUIDE.md`
- **Data usage**: See `docs/DATASET_GUIDE.md`
- **Report writing**: See `docs/PROJECT_REPORT_TEMPLATE.md`

## Thesis Timeline Suggestion

- **Week 1**: Setup environment, run initial benchmarks
- **Week 2**: Collect data (multiple runs), verify consistency
- **Week 3**: Analyze results, create custom plots
- **Week 4**: Write methodology and results sections
- **Week 5**: Write introduction, background, discussion
- **Week 6**: Finalize report, prepare presentation

Good luck with your graduation project! 🎓
