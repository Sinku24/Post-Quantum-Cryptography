# 📚 Complete Code Explanation - PQC Benchmark Suite

## 🎯 Project Overview

**Purpose**: Benchmark Post-Quantum Cryptography (PQC) algorithms

**What it does**:
- Measures performance of ML-KEM (Kyber) and ML-DSA (Dilithium)
- Compares with classical algorithms (RSA, ECDSA)
- Tests hybrid schemes, network simulation, quantum threat analysis
- Generates comprehensive reports and visualizations

---

## 📁 Project Structure

```
GradProject/
├── Dockerfile              # Container setup
├── requirements.txt        # Python dependencies
├── src/
│   ├── main.py            # CLI entry point
│   ├── benchmarks/        # Benchmarking code
│   ├── analysis/          # Analysis tools
│   ├── visualization/     # Plotting tools
│   └── dashboard/         # Web interface
└── results/               # Output directory
```

---

## 🐳 Dockerfile Explained

```dockerfile
# Line 2: Start with Ubuntu 22.04
FROM ubuntu:22.04

# Line 5: Prevent interactive prompts
ENV DEBIAN_FRONTEND=noninteractive

# Line 8: Install git and SSL certificates
RUN apt-get update && apt-get install -y git ca-certificates

# Lines 11-19: Install build tools
RUN apt-get install -y \
    build-essential \    # gcc, g++, make
    cmake \              # Build system
    ninja-build \        # Fast compiler
    libssl-dev \         # OpenSSL
    python3 \            # Python
    python3-pip          # Package manager

# Line 25: Copy liboqs source code
COPY liboqs-main/liboqs-main/ /tmp/liboqs-src/

# Lines 31-39: Build liboqs library
RUN cmake -S /tmp/liboqs-src -B /tmp/liboqs-build -GNinja \
 && ninja -C /tmp/liboqs-build \
 && ninja -C /tmp/liboqs-build install

# Line 52: Install Python packages
RUN pip3 install liboqs-python && pip3 install -r requirements.txt

# Lines 55-56: Copy application code
COPY src/ ./src/

# Line 62-63: Set environment
ENV PYTHONPATH=/app
ENV LD_LIBRARY_PATH=/usr/local/lib

# Line 66: Default command
CMD ["python3", "src/main.py", "benchmark"]
```

**What each part does**:
1. **FROM**: Base operating system
2. **RUN apt-get**: Install system packages
3. **COPY liboqs**: Copy PQC library source
4. **RUN cmake/ninja**: Compile the library
5. **RUN pip3**: Install Python packages
6. **COPY src/**: Copy your code
7. **ENV**: Set environment variables
8. **CMD**: What runs when container starts

---

## 📄 Main Files Explained

### **src/main.py** - Entry Point

```python
# What it does:
# - Provides CLI commands
# - Orchestrates benchmarks
# - Saves results

# Key commands:
@cli.command()
def benchmark():
    """Run PQC benchmarks"""
    # 1. Benchmark ML-KEM
    # 2. Benchmark ML-DSA
    # 3. Generate reports

@cli.command()
def advanced_suite():
    """Run ALL features"""
    # 1. PQC benchmarks
    # 2. Classical benchmarks
    # 3. Hybrid benchmarks
    # 4. Network simulation
    # 5. Quantum estimation
    # 6. ML prediction
```

### **src/benchmarks/kem_benchmark.py** - ML-KEM Tests

```python
class KEMBenchmark:
    """Benchmark Kyber algorithms"""
    
    def benchmark_keygen(self):
        """Measure key generation time"""
        # Generate 1000 key pairs
        # Measure time for each
        # Calculate statistics
    
    def benchmark_encap(self):
        """Measure encapsulation time"""
        # Encapsulate shared secret
        # Measure time
    
    def benchmark_decap(self):
        """Measure decapsulation time"""
        # Decapsulate shared secret
        # Measure time
```

### **src/benchmarks/hybrid_benchmark.py** - Hybrid Crypto

```python
def benchmark_hybrid_kem(classical, pqc):
    """Test Classical + PQC combination"""
    # Example: X25519 + Kyber768
    # Measure combined performance
    # Return total time and sizes
```

### **src/benchmarks/network_simulator.py** - Network Tests

```python
def simulate_tls_handshake(algorithm, network):
    """Simulate TLS handshake"""
    # 1. Client sends hello
    # 2. Server responds
    # 3. Calculate total time
    # 4. Account for network latency
```

### **src/analysis/quantum_estimator.py** - Threat Analysis

```python
def estimate_rsa_attack(key_size):
    """Calculate qubits needed to break RSA"""
    # Based on Shor's algorithm
    # Returns: qubits, time, feasibility
    
    # Example:
    # RSA-2048 needs 20M qubits, 8 hours
```

### **src/analysis/ml_predictor.py** - ML Prediction

```python
def train_models(benchmark_results):
    """Train ML model"""
    # 1. Extract features (CPU, RAM, etc.)
    # 2. Train linear regression
    # 3. Predict on new systems
```

### **src/dashboard/app.py** - Web Interface

```python
app = Flask(__name__)

@app.route('/')
def index():
    """Show dashboard"""
    # Display charts and results
    
@socketio.on('start_benchmark')
def start():
    """Run benchmark from web"""
    # Start benchmarking
    # Send live updates
```

---

## 🔄 How It All Works

```
1. User runs command:
   docker run pqc-benchmark python3 src/main.py advanced-suite

2. main.py calls functions:
   ├─ benchmark_all_kem_algorithms()
   ├─ benchmark_all_classical_algorithms()
   └─ benchmark_network_performance()

3. Each function:
   ├─ Runs crypto operations many times
   ├─ Measures time and memory
   └─ Returns results

4. Results are saved:
   ├─ CSV files (data)
   ├─ PNG files (plots)
   └─ Excel files (formatted)

5. User analyzes:
   └─ Open files in Excel/Python
```

---

## 🎓 Key Concepts

**Benchmarking**: Running operations many times to measure average performance

**ML-KEM (Kyber)**: Post-quantum key exchange algorithm

**ML-DSA (Dilithium)**: Post-quantum signature algorithm

**Hybrid**: Combining classical + PQC for transition period

**Docker**: Packages everything needed to run the code

**liboqs**: C library implementing PQC algorithms

---

## 📊 Output Files

```
results/
├── pqc_results.csv              # PQC performance data
├── classical_results.csv        # RSA/ECDSA data
├── hybrid_results.csv           # Hybrid schemes
├── network_results.csv          # TLS simulation
├── quantum_estimates.csv        # Threat analysis
└── ml_predictions.csv           # ML predictions
```

---

## 🚀 Quick Reference

**Build**: `docker build -t pqc-benchmark .`

**Run**: `docker run -v ${PWD}/results:/app/results pqc-benchmark python3 src/main.py advanced-suite --iterations 1000`

**Duration**: ~90 minutes for full benchmark

**Output**: 6 CSV files + plots

---

This is your complete PQC benchmark suite! 🎉
