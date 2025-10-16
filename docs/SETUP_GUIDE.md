# Setup Guide - PQC Benchmark Suite

This guide provides detailed instructions for setting up the benchmarking environment on different platforms.

## Table of Contents
1. [Windows with WSL2 (Recommended)](#windows-wsl2)
2. [Native Windows](#native-windows)
3. [Linux](#linux)
4. [Docker](#docker)
5. [Troubleshooting](#troubleshooting)

---

## Windows with WSL2 (Recommended) {#windows-wsl2}

### Prerequisites
- Windows 10 version 2004+ or Windows 11
- Administrator access

### Step 1: Install WSL2
```powershell
# Run in PowerShell as Administrator
wsl --install
```

Restart your computer when prompted.

### Step 2: Set up Ubuntu in WSL2
```bash
# Update package lists
sudo apt update && sudo apt upgrade -y

# Install build tools
sudo apt install -y build-essential cmake ninja-build git libssl-dev python3 python3-pip
```

### Step 3: Build and Install liboqs
```bash
# Clone liboqs
cd ~
git clone --depth 1 https://github.com/open-quantum-safe/liboqs.git
cd liboqs

# Build
mkdir build && cd build
cmake -GNinja -DCMAKE_INSTALL_PREFIX=/usr/local ..
ninja

# Install
sudo ninja install
sudo ldconfig
```

### Step 4: Install Python Dependencies
```bash
# Navigate to project directory
cd /mnt/d/AOU/GradProject  # Adjust path as needed

# Install liboqs-python
pip3 install liboqs-python

# Install project requirements
pip3 install -r requirements.txt
```

### Step 5: Verify Installation
```bash
python3 -c "import oqs; print('liboqs version:', oqs.oqs_version())"
```

---

## Native Windows {#native-windows}

### Prerequisites
- Visual Studio 2019 or 2022 with C++ tools
- CMake
- Git

### Step 1: Install vcpkg
```powershell
# Clone vcpkg
cd C:\
git clone https://github.com/microsoft/vcpkg.git
cd vcpkg
.\bootstrap-vcpkg.bat
```

### Step 2: Install liboqs via vcpkg
```powershell
.\vcpkg install liboqs:x64-windows
.\vcpkg integrate install
```

### Step 3: Install Python Dependencies
```powershell
cd D:\AOU\GradProject

# Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### Step 4: Build liboqs-python (if needed)
```powershell
# Set environment variables
$env:LIBOQS_INCLUDE_DIR="C:\vcpkg\installed\x64-windows\include"
$env:LIBOQS_LIB_DIR="C:\vcpkg\installed\x64-windows\lib"

pip install liboqs-python
```

---

## Linux {#linux}

### Ubuntu/Debian
```bash
# Install dependencies
sudo apt update
sudo apt install -y build-essential cmake ninja-build git libssl-dev python3 python3-pip

# Build liboqs
git clone --depth 1 https://github.com/open-quantum-safe/liboqs.git
cd liboqs && mkdir build && cd build
cmake -GNinja -DCMAKE_INSTALL_PREFIX=/usr/local ..
ninja && sudo ninja install
sudo ldconfig

# Install Python packages
cd /path/to/GradProject
pip3 install -r requirements.txt
```

### Fedora/RHEL
```bash
# Install dependencies
sudo dnf install -y gcc gcc-c++ cmake ninja-build git openssl-devel python3 python3-pip

# Build liboqs (same as Ubuntu)
# ...

# Install Python packages
pip3 install -r requirements.txt
```

---

## Docker {#docker}

### Build Docker Image
```bash
cd D:\AOU\GradProject
docker build -t pqc-benchmark .
```

### Run Benchmarks
```bash
# Run with default settings (1000 iterations)
docker run -v ${PWD}/results:/app/results pqc-benchmark

# Run with custom iterations
docker run -v ${PWD}/results:/app/results pqc-benchmark \
    python3 src/main.py benchmark --iterations 500

# Interactive mode
docker run -it -v ${PWD}/results:/app/results pqc-benchmark bash
```

---

## Troubleshooting {#troubleshooting}

### Issue: "ModuleNotFoundError: No module named 'oqs'"

**Solution:**
```bash
pip install liboqs-python
```

If that fails, ensure liboqs is installed and visible:
```bash
# Linux/WSL
export LD_LIBRARY_PATH=/usr/local/lib:$LD_LIBRARY_PATH
ldconfig -p | grep liboqs

# Windows
# Add C:\vcpkg\installed\x64-windows\bin to PATH
```

### Issue: "cmake: command not found"

**Solution:**
```bash
# Ubuntu/Debian
sudo apt install cmake

# Windows
# Download from https://cmake.org/download/
```

### Issue: Slow benchmarks or high variance

**Possible causes:**
1. Background processes consuming CPU
2. Thermal throttling
3. Power-saving mode enabled

**Solutions:**
- Close unnecessary applications
- Ensure laptop is plugged in
- Disable CPU frequency scaling (Linux):
  ```bash
  sudo cpupower frequency-set --governor performance
  ```

### Issue: Memory profiling errors

**Solution:**
Reduce memory sampling frequency in `src/benchmarks/utils.py`:
```python
# Change line ~90
if measure_memory and _ % 50 == 0:  # Sample every 50th instead of 10th
```

### Issue: Permission denied on WSL

**Solution:**
```bash
# Fix file permissions
chmod +x src/main.py
```

---

## Performance Tips

1. **Run on AC power** - Laptops throttle on battery
2. **Close background apps** - Browsers, IDEs, etc.
3. **Use performance governor** (Linux):
   ```bash
   echo performance | sudo tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor
   ```
4. **Increase iterations** for more stable results:
   ```bash
   python src/main.py benchmark --iterations 5000
   ```

---

## Next Steps

After successful setup:
1. Run `python src/main.py info` to verify system detection
2. Run `python src/main.py list-algorithms` to see available algorithms
3. Start with a quick test: `python src/main.py single -a Kyber512 -i 100`
4. Run full benchmark: `python src/main.py benchmark --iterations 1000`

For questions or issues, refer to:
- liboqs documentation: https://github.com/open-quantum-safe/liboqs
- liboqs-python: https://github.com/open-quantum-safe/liboqs-python
