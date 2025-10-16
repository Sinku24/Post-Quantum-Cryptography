"""
Platform Detection and Multi-Architecture Support
Detect system platform and provide platform-specific optimizations.
"""

import platform
import subprocess
import os
import psutil
from typing import Dict, Optional
from dataclasses import dataclass


@dataclass
class PlatformInfo:
    """Comprehensive platform information."""
    os_name: str
    os_version: str
    architecture: str
    cpu_model: str
    cpu_cores: int
    cpu_threads: int
    cpu_freq_mhz: float
    cache_l1_kb: Optional[int]
    cache_l2_kb: Optional[int]
    cache_l3_kb: Optional[int]
    ram_gb: float
    is_arm: bool
    is_x86: bool
    is_virtual: bool
    supports_aes_ni: bool
    supports_avx2: bool
    supports_avx512: bool


class PlatformDetector:
    """Detect and analyze system platform."""
    
    @staticmethod
    def detect() -> PlatformInfo:
        """Detect comprehensive platform information."""
        # Basic OS info
        os_name = platform.system()
        os_version = platform.version()
        architecture = platform.machine()
        
        # CPU info
        cpu_model = PlatformDetector._get_cpu_model()
        cpu_cores = psutil.cpu_count(logical=False) or 1
        cpu_threads = psutil.cpu_count(logical=True) or 1
        cpu_freq = psutil.cpu_freq()
        cpu_freq_mhz = cpu_freq.current if cpu_freq else 0
        
        # Cache info
        cache_l1, cache_l2, cache_l3 = PlatformDetector._get_cache_sizes()
        
        # RAM
        ram_gb = psutil.virtual_memory().total / (1024**3)
        
        # Architecture detection
        is_arm = 'arm' in architecture.lower() or 'aarch64' in architecture.lower()
        is_x86 = 'x86' in architecture.lower() or 'amd64' in architecture.lower()
        
        # Virtualization detection
        is_virtual = PlatformDetector._detect_virtualization()
        
        # CPU features
        supports_aes_ni = PlatformDetector._check_cpu_feature('aes')
        supports_avx2 = PlatformDetector._check_cpu_feature('avx2')
        supports_avx512 = PlatformDetector._check_cpu_feature('avx512')
        
        return PlatformInfo(
            os_name=os_name,
            os_version=os_version,
            architecture=architecture,
            cpu_model=cpu_model,
            cpu_cores=cpu_cores,
            cpu_threads=cpu_threads,
            cpu_freq_mhz=cpu_freq_mhz,
            cache_l1_kb=cache_l1,
            cache_l2_kb=cache_l2,
            cache_l3_kb=cache_l3,
            ram_gb=ram_gb,
            is_arm=is_arm,
            is_x86=is_x86,
            is_virtual=is_virtual,
            supports_aes_ni=supports_aes_ni,
            supports_avx2=supports_avx2,
            supports_avx512=supports_avx512
        )
    
    @staticmethod
    def _get_cpu_model() -> str:
        """Get CPU model name."""
        try:
            if platform.system() == 'Windows':
                return platform.processor()
            elif platform.system() == 'Darwin':  # macOS
                cmd = "sysctl -n machdep.cpu.brand_string"
                return subprocess.check_output(cmd, shell=True).decode().strip()
            else:  # Linux
                with open('/proc/cpuinfo', 'r') as f:
                    for line in f:
                        if 'model name' in line:
                            return line.split(':')[1].strip()
        except:
            pass
        return 'Unknown CPU'
    
    @staticmethod
    def _get_cache_sizes() -> tuple:
        """Get CPU cache sizes (L1, L2, L3) in KB."""
        try:
            if platform.system() == 'Linux':
                l1 = PlatformDetector._read_cache_size('/sys/devices/system/cpu/cpu0/cache/index0/size')
                l2 = PlatformDetector._read_cache_size('/sys/devices/system/cpu/cpu0/cache/index2/size')
                l3 = PlatformDetector._read_cache_size('/sys/devices/system/cpu/cpu0/cache/index3/size')
                return l1, l2, l3
            elif platform.system() == 'Darwin':  # macOS
                l1 = int(subprocess.check_output("sysctl -n hw.l1dcachesize", shell=True)) // 1024
                l2 = int(subprocess.check_output("sysctl -n hw.l2cachesize", shell=True)) // 1024
                l3 = int(subprocess.check_output("sysctl -n hw.l3cachesize", shell=True)) // 1024
                return l1, l2, l3
        except:
            pass
        return None, None, None
    
    @staticmethod
    def _read_cache_size(path: str) -> Optional[int]:
        """Read cache size from sysfs."""
        try:
            with open(path, 'r') as f:
                size_str = f.read().strip()
                if size_str.endswith('K'):
                    return int(size_str[:-1])
                elif size_str.endswith('M'):
                    return int(size_str[:-1]) * 1024
        except:
            pass
        return None
    
    @staticmethod
    def _detect_virtualization() -> bool:
        """Detect if running in a virtual machine."""
        try:
            if platform.system() == 'Linux':
                with open('/proc/cpuinfo', 'r') as f:
                    content = f.read().lower()
                    return any(vm in content for vm in ['hypervisor', 'vmware', 'virtualbox', 'kvm', 'qemu'])
            elif platform.system() == 'Windows':
                # Check for common VM indicators
                result = subprocess.check_output('systeminfo', shell=True).decode().lower()
                return any(vm in result for vm in ['vmware', 'virtualbox', 'hyper-v', 'virtual'])
        except:
            pass
        return False
    
    @staticmethod
    def _check_cpu_feature(feature: str) -> bool:
        """Check if CPU supports a specific feature."""
        try:
            if platform.system() == 'Linux':
                with open('/proc/cpuinfo', 'r') as f:
                    for line in f:
                        if 'flags' in line:
                            return feature.lower() in line.lower()
            elif platform.system() == 'Darwin':  # macOS
                result = subprocess.check_output(f"sysctl -n hw.optional.{feature}", shell=True).decode().strip()
                return result == '1'
            elif platform.system() == 'Windows':
                # Windows CPU feature detection is more complex
                # For now, assume modern x86 CPUs have AES-NI and AVX2
                if feature == 'aes':
                    return True
                elif feature == 'avx2':
                    return True
        except:
            pass
        return False
    
    @staticmethod
    def get_optimization_flags() -> Dict[str, str]:
        """Get compiler optimization flags for current platform."""
        info = PlatformDetector.detect()
        
        flags = {
            'CFLAGS': '',
            'CXXFLAGS': '',
            'LDFLAGS': ''
        }
        
        if info.is_x86:
            base_flags = '-O3 -march=native'
            if info.supports_aes_ni:
                base_flags += ' -maes'
            if info.supports_avx2:
                base_flags += ' -mavx2'
            if info.supports_avx512:
                base_flags += ' -mavx512f'
            
            flags['CFLAGS'] = base_flags
            flags['CXXFLAGS'] = base_flags
        
        elif info.is_arm:
            flags['CFLAGS'] = '-O3 -mcpu=native'
            flags['CXXFLAGS'] = '-O3 -mcpu=native'
        
        return flags
    
    @staticmethod
    def print_platform_info():
        """Print detailed platform information."""
        info = PlatformDetector.detect()
        
        print("\n" + "="*60)
        print("PLATFORM INFORMATION")
        print("="*60)
        print(f"OS:              {info.os_name} {info.os_version}")
        print(f"Architecture:    {info.architecture}")
        print(f"CPU Model:       {info.cpu_model}")
        print(f"CPU Cores:       {info.cpu_cores} physical, {info.cpu_threads} logical")
        print(f"CPU Frequency:   {info.cpu_freq_mhz:.0f} MHz")
        
        if info.cache_l1_kb:
            print(f"L1 Cache:        {info.cache_l1_kb} KB")
        if info.cache_l2_kb:
            print(f"L2 Cache:        {info.cache_l2_kb} KB")
        if info.cache_l3_kb:
            print(f"L3 Cache:        {info.cache_l3_kb} KB")
        
        print(f"RAM:             {info.ram_gb:.2f} GB")
        print(f"Virtualized:     {'Yes' if info.is_virtual else 'No'}")
        
        print("\nCPU Features:")
        print(f"  AES-NI:        {'✓' if info.supports_aes_ni else '✗'}")
        print(f"  AVX2:          {'✓' if info.supports_avx2 else '✗'}")
        print(f"  AVX-512:       {'✓' if info.supports_avx512 else '✗'}")
        print("="*60 + "\n")
        
        return info


class MultiPlatformBenchmark:
    """Platform-aware benchmarking with optimizations."""
    
    def __init__(self):
        self.platform_info = PlatformDetector.detect()
    
    def get_recommended_iterations(self) -> int:
        """Get recommended iteration count based on platform."""
        # Adjust iterations based on CPU performance
        if self.platform_info.cpu_freq_mhz > 3000 and self.platform_info.cpu_cores >= 8:
            return 2000  # High-end system
        elif self.platform_info.cpu_freq_mhz > 2000 and self.platform_info.cpu_cores >= 4:
            return 1000  # Mid-range system
        else:
            return 500   # Low-end system
    
    def get_parallel_workers(self) -> int:
        """Get recommended number of parallel workers."""
        # Use 75% of available cores
        return max(1, int(self.platform_info.cpu_cores * 0.75))
    
    def estimate_benchmark_duration(self, iterations: int, num_algorithms: int) -> float:
        """
        Estimate benchmark duration in minutes.
        
        Args:
            iterations: Number of iterations per algorithm
            num_algorithms: Number of algorithms to benchmark
        
        Returns:
            Estimated duration in minutes
        """
        # Base time per iteration (microseconds)
        base_time_us = 100
        
        # Adjust for CPU performance
        cpu_factor = 3000 / self.platform_info.cpu_freq_mhz
        
        # Adjust for virtualization overhead
        vm_factor = 1.3 if self.platform_info.is_virtual else 1.0
        
        # Total time
        total_us = base_time_us * iterations * num_algorithms * cpu_factor * vm_factor
        total_minutes = total_us / (1_000_000 * 60)
        
        return total_minutes
    
    def get_platform_specific_notes(self) -> list:
        """Get platform-specific notes and recommendations."""
        notes = []
        
        if self.platform_info.is_virtual:
            notes.append("⚠️  Running in virtual machine - expect 20-30% performance overhead")
        
        if self.platform_info.cpu_cores < 4:
            notes.append("⚠️  Low core count - consider reducing iterations")
        
        if self.platform_info.ram_gb < 8:
            notes.append("⚠️  Low RAM - monitor memory usage during benchmarks")
        
        if not self.platform_info.supports_aes_ni:
            notes.append("⚠️  AES-NI not available - symmetric crypto will be slower")
        
        if self.platform_info.is_arm:
            notes.append("ℹ️  ARM architecture - results may differ from x86 benchmarks")
        
        if self.platform_info.supports_avx512:
            notes.append("✓ AVX-512 available - optimal performance for vectorized operations")
        
        return notes


def compare_platforms(results_by_platform: Dict[str, list]) -> Dict:
    """
    Compare benchmark results across different platforms.
    
    Args:
        results_by_platform: Dict mapping platform name to benchmark results
    
    Returns:
        Comparison analysis
    """
    comparison = {
        'platforms': list(results_by_platform.keys()),
        'algorithms': {},
        'platform_rankings': {}
    }
    
    # Extract unique algorithms
    all_algorithms = set()
    for results in results_by_platform.values():
        for result in results:
            all_algorithms.add(result.get('algorithm', ''))
    
    # Compare each algorithm across platforms
    for algorithm in all_algorithms:
        comparison['algorithms'][algorithm] = {}
        
        for platform_name, results in results_by_platform.items():
            # Find result for this algorithm
            alg_result = next((r for r in results if r.get('algorithm') == algorithm), None)
            
            if alg_result:
                comparison['algorithms'][algorithm][platform_name] = {
                    'keygen_us': alg_result.get('keygen_median_us', 0),
                    'operation_us': alg_result.get('encap_median_us') or alg_result.get('sign_median_us', 0)
                }
    
    return comparison
