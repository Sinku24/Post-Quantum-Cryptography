"""
Utility functions for benchmarking PQC algorithms.
Provides timing, memory profiling, and statistical analysis.
"""

import time
import tracemalloc
import statistics
from typing import List, Dict, Callable, Any
from dataclasses import dataclass
import psutil
import os


@dataclass
class BenchmarkResult:
    """Container for benchmark measurements."""
    algorithm: str
    operation: str
    iterations: int
    median_us: float
    mean_us: float
    std_dev_us: float
    min_us: float
    max_us: float
    p95_us: float
    p99_us: float
    memory_kb: float
    ops_per_sec: float


class Timer:
    """High-precision timer for cryptographic operations."""
    
    def __init__(self):
        self.start_time = None
        self.elapsed_ns = 0
    
    def __enter__(self):
        self.start_time = time.perf_counter_ns()
        return self
    
    def __exit__(self, *args):
        self.elapsed_ns = time.perf_counter_ns() - self.start_time
    
    @property
    def elapsed_us(self) -> float:
        """Return elapsed time in microseconds."""
        return self.elapsed_ns / 1000.0
    
    @property
    def elapsed_ms(self) -> float:
        """Return elapsed time in milliseconds."""
        return self.elapsed_ns / 1_000_000.0


class MemoryProfiler:
    """Memory usage profiler for operations."""
    
    def __init__(self):
        self.peak_kb = 0
        self.start_mem = 0
    
    def __enter__(self):
        tracemalloc.start()
        self.start_mem = tracemalloc.get_traced_memory()[0]
        return self
    
    def __exit__(self, *args):
        current, peak = tracemalloc.get_traced_memory()
        self.peak_kb = (peak - self.start_mem) / 1024.0
        tracemalloc.stop()


def benchmark_operation(
    operation: Callable,
    iterations: int = 1000,
    warmup: int = 100,
    measure_memory: bool = True
) -> Dict[str, Any]:
    """
    Benchmark a cryptographic operation with statistical analysis.
    
    Args:
        operation: Function to benchmark (should be idempotent)
        iterations: Number of measurement iterations
        warmup: Number of warmup iterations to discard
        measure_memory: Whether to profile memory usage
    
    Returns:
        Dictionary with timing and memory statistics
    """
    # Warmup phase
    for _ in range(warmup):
        operation()
    
    # Measurement phase
    timings_us = []
    memory_samples = []
    
    for _ in range(iterations):
        # Time measurement
        with Timer() as timer:
            operation()
        timings_us.append(timer.elapsed_us)
        
        # Memory measurement (sample every 10th iteration to reduce overhead)
        if measure_memory and _ % 10 == 0:
            with MemoryProfiler() as profiler:
                operation()
            memory_samples.append(profiler.peak_kb)
    
    # Statistical analysis
    timings_sorted = sorted(timings_us)
    median_us = statistics.median(timings_sorted)
    mean_us = statistics.mean(timings_sorted)
    std_dev_us = statistics.stdev(timings_sorted) if len(timings_sorted) > 1 else 0.0
    min_us = min(timings_sorted)
    max_us = max(timings_sorted)
    
    # Percentiles
    p95_idx = int(len(timings_sorted) * 0.95)
    p99_idx = int(len(timings_sorted) * 0.99)
    p95_us = timings_sorted[p95_idx]
    p99_us = timings_sorted[p99_idx]
    
    # Memory
    avg_memory_kb = statistics.mean(memory_samples) if memory_samples else 0.0
    
    # Throughput
    ops_per_sec = 1_000_000.0 / median_us if median_us > 0 else 0.0
    
    return {
        'iterations': iterations,
        'median_us': median_us,
        'mean_us': mean_us,
        'std_dev_us': std_dev_us,
        'min_us': min_us,
        'max_us': max_us,
        'p95_us': p95_us,
        'p99_us': p99_us,
        'memory_kb': avg_memory_kb,
        'ops_per_sec': ops_per_sec,
        'raw_timings': timings_sorted  # For advanced analysis
    }


def get_system_info() -> Dict[str, Any]:
    """Collect system information for reproducibility."""
    return {
        'cpu': get_cpu_info(),
        'cpu_count': psutil.cpu_count(logical=True),
        'cpu_freq_mhz': psutil.cpu_freq().current if psutil.cpu_freq() else 'N/A',
        'total_memory_gb': round(psutil.virtual_memory().total / (1024**3), 2),
        'os': os.name,
        'platform': os.sys.platform,
    }


def get_cpu_info() -> str:
    """Get CPU model name."""
    try:
        if os.name == 'nt':  # Windows
            import platform
            return platform.processor()
        else:  # Linux/Unix
            with open('/proc/cpuinfo', 'r') as f:
                for line in f:
                    if 'model name' in line:
                        return line.split(':')[1].strip()
    except:
        pass
    return 'Unknown CPU'


def format_size(bytes_val: int) -> str:
    """Format byte size in human-readable format."""
    if bytes_val < 1024:
        return f"{bytes_val} B"
    elif bytes_val < 1024**2:
        return f"{bytes_val/1024:.2f} KB"
    else:
        return f"{bytes_val/(1024**2):.2f} MB"


def format_time(us: float) -> str:
    """Format time in human-readable format."""
    if us < 1000:
        return f"{us:.2f} μs"
    elif us < 1_000_000:
        return f"{us/1000:.2f} ms"
    else:
        return f"{us/1_000_000:.2f} s"


def print_benchmark_summary(result: BenchmarkResult):
    """Pretty-print benchmark results to console."""
    print(f"\n{'='*60}")
    print(f"Algorithm: {result.algorithm}")
    print(f"Operation: {result.operation}")
    print(f"{'='*60}")
    print(f"Iterations:     {result.iterations}")
    print(f"Median:         {format_time(result.median_us)}")
    print(f"Mean:           {format_time(result.mean_us)}")
    print(f"Std Dev:        {format_time(result.std_dev_us)}")
    print(f"Min:            {format_time(result.min_us)}")
    print(f"Max:            {format_time(result.max_us)}")
    print(f"95th %ile:      {format_time(result.p95_us)}")
    print(f"99th %ile:      {format_time(result.p99_us)}")
    print(f"Memory:         {result.memory_kb:.2f} KB")
    print(f"Throughput:     {result.ops_per_sec:.2f} ops/sec")
    print(f"{'='*60}\n")
