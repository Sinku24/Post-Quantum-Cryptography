"""
Energy Consumption Profiler for PQC Benchmarks
Measures energy consumption per cryptographic operation.
"""

import time
import platform
from typing import Dict, Optional
from pathlib import Path


class EnergyProfiler:
    """Profile energy consumption of cryptographic operations."""
    
    def __init__(self):
        self.platform = platform.system()
        self.energy_available = self._check_energy_support()
    
    def _check_energy_support(self) -> bool:
        """Check if energy profiling is available on this platform."""
        if self.platform == "Linux":
            # Check for Intel RAPL (Running Average Power Limit)
            rapl_path = Path("/sys/class/powercap/intel-rapl")
            if rapl_path.exists():
                return True
            
            # Check for perf (Linux performance counters)
            try:
                import subprocess
                result = subprocess.run(['which', 'perf'], 
                                      capture_output=True, 
                                      text=True)
                if result.returncode == 0:
                    return True
            except:
                pass
        
        elif self.platform == "Windows":
            # Windows doesn't have built-in energy APIs easily accessible
            # Would need specialized tools like Intel Power Gadget
            return False
        
        elif self.platform == "Darwin":  # macOS
            # macOS has powermetrics but requires root
            return False
        
        return False
    
    def measure_energy(self, operation_func, iterations: int = 100) -> Dict:
        """
        Measure energy consumption of an operation.
        
        Args:
            operation_func: Function to measure
            iterations: Number of times to run the operation
        
        Returns:
            Dictionary with energy metrics
        """
        if not self.energy_available:
            return {
                'energy_available': False,
                'message': 'Energy profiling not available on this platform',
                'platform': self.platform,
                'recommendation': self._get_recommendation()
            }
        
        # Linux with RAPL support
        if self.platform == "Linux":
            return self._measure_energy_rapl(operation_func, iterations)
        
        return {
            'energy_available': False,
            'message': 'Energy profiling not implemented for this platform'
        }
    
    def _measure_energy_rapl(self, operation_func, iterations: int) -> Dict:
        """Measure energy using Intel RAPL on Linux."""
        try:
            # Read initial energy
            energy_before = self._read_rapl_energy()
            time_before = time.perf_counter()
            
            # Run operations
            for _ in range(iterations):
                operation_func()
            
            # Read final energy
            time_after = time.perf_counter()
            energy_after = self._read_rapl_energy()
            
            # Calculate metrics
            total_energy_uj = energy_after - energy_before  # microjoules
            total_energy_j = total_energy_uj / 1_000_000  # joules
            duration_s = time_after - time_before
            
            energy_per_op_uj = total_energy_uj / iterations
            energy_per_op_mj = energy_per_op_uj / 1000  # millijoules
            
            avg_power_w = total_energy_j / duration_s if duration_s > 0 else 0
            
            return {
                'energy_available': True,
                'total_energy_j': total_energy_j,
                'energy_per_op_mj': energy_per_op_mj,
                'energy_per_op_uj': energy_per_op_uj,
                'average_power_w': avg_power_w,
                'duration_s': duration_s,
                'iterations': iterations,
                'platform': 'Linux (Intel RAPL)'
            }
        
        except Exception as e:
            return {
                'energy_available': False,
                'error': str(e),
                'message': 'Failed to read RAPL energy counters'
            }
    
    def _read_rapl_energy(self) -> int:
        """Read current energy from Intel RAPL."""
        # RAPL provides energy counters in microjoules
        # Path: /sys/class/powercap/intel-rapl/intel-rapl:0/energy_uj
        
        rapl_base = Path("/sys/class/powercap/intel-rapl")
        
        # Sum energy from all RAPL domains (package, cores, uncore, dram)
        total_energy = 0
        
        for domain in rapl_base.glob("intel-rapl:*"):
            energy_file = domain / "energy_uj"
            if energy_file.exists():
                try:
                    with open(energy_file, 'r') as f:
                        total_energy += int(f.read().strip())
                except:
                    pass
        
        return total_energy
    
    def _get_recommendation(self) -> str:
        """Get platform-specific recommendation for energy profiling."""
        if self.platform == "Linux":
            return (
                "Install perf tools: sudo apt-get install linux-tools-common\n"
                "Or use Intel RAPL if available (requires Intel CPU)\n"
                "Or use external power meter (e.g., Watts Up? PRO)"
            )
        elif self.platform == "Windows":
            return (
                "Install Intel Power Gadget: https://software.intel.com/content/www/us/en/develop/articles/intel-power-gadget.html\n"
                "Or use external power meter"
            )
        elif self.platform == "Darwin":
            return (
                "Use powermetrics (requires root): sudo powermetrics --samplers cpu_power\n"
                "Or use external power meter"
            )
        else:
            return "Use external power meter for accurate measurements"
    
    def estimate_battery_impact(self, energy_per_op_mj: float, 
                                battery_capacity_mah: int = 3000,
                                voltage: float = 3.7) -> Dict:
        """
        Estimate battery impact of cryptographic operations.
        
        Args:
            energy_per_op_mj: Energy per operation in millijoules
            battery_capacity_mah: Battery capacity in mAh (default: 3000 mAh)
            voltage: Battery voltage (default: 3.7V for Li-ion)
        
        Returns:
            Dictionary with battery impact estimates
        """
        # Convert battery capacity to joules
        battery_capacity_j = (battery_capacity_mah / 1000) * voltage * 3600
        
        # Calculate operations per full battery
        ops_per_battery = battery_capacity_j / (energy_per_op_mj / 1000)
        
        # Calculate battery drain per operation
        battery_drain_percent = (energy_per_op_mj / 1000) / battery_capacity_j * 100
        
        return {
            'battery_capacity_mah': battery_capacity_mah,
            'battery_capacity_j': battery_capacity_j,
            'operations_per_full_battery': int(ops_per_battery),
            'battery_drain_per_op_percent': battery_drain_percent,
            'battery_drain_per_1000_ops_percent': battery_drain_percent * 1000
        }
    
    def estimate_datacenter_cost(self, energy_per_op_mj: float,
                                 ops_per_day: int = 1_000_000,
                                 electricity_cost_per_kwh: float = 0.10) -> Dict:
        """
        Estimate data center energy cost.
        
        Args:
            energy_per_op_mj: Energy per operation in millijoules
            ops_per_day: Operations per day
            electricity_cost_per_kwh: Cost per kWh (default: $0.10)
        
        Returns:
            Dictionary with cost estimates
        """
        # Energy per day
        energy_per_day_j = (energy_per_op_mj / 1000) * ops_per_day
        energy_per_day_kwh = energy_per_day_j / 3_600_000
        
        # Cost per day
        cost_per_day = energy_per_day_kwh * electricity_cost_per_kwh
        
        # Annual estimates
        energy_per_year_kwh = energy_per_day_kwh * 365
        cost_per_year = cost_per_day * 365
        
        return {
            'operations_per_day': ops_per_day,
            'energy_per_day_kwh': energy_per_day_kwh,
            'energy_per_year_kwh': energy_per_year_kwh,
            'cost_per_day_usd': cost_per_day,
            'cost_per_year_usd': cost_per_year,
            'electricity_cost_per_kwh': electricity_cost_per_kwh
        }


# Example usage and integration
def add_energy_profiling_to_benchmark(benchmark_results: list) -> list:
    """
    Add energy profiling to existing benchmark results.
    
    Args:
        benchmark_results: List of benchmark result dictionaries
    
    Returns:
        Updated results with energy metrics
    """
    profiler = EnergyProfiler()
    
    if not profiler.energy_available:
        print("\n⚠️  Energy profiling not available on this platform")
        print(f"Platform: {profiler.platform}")
        print(f"Recommendation: {profiler._get_recommendation()}")
        return benchmark_results
    
    print("\n✓ Energy profiling available")
    print("Adding energy measurements to benchmarks...")
    
    # Add energy metrics to each result
    # (In practice, you'd re-run operations with energy profiling)
    for result in benchmark_results:
        # Placeholder - would need actual energy measurement
        result['energy_profiling_available'] = True
        result['energy_note'] = 'Energy profiling requires re-running benchmarks'
    
    return benchmark_results


# Visualization helper
def plot_energy_comparison(results_with_energy: list, output_path: Path):
    """Generate energy consumption comparison plots."""
    import matplotlib.pyplot as plt
    import numpy as np
    
    # Extract energy data
    algorithms = []
    energies = []
    
    for result in results_with_energy:
        if 'energy_per_op_mj' in result:
            algorithms.append(result['algorithm'])
            energies.append(result['energy_per_op_mj'])
    
    if not energies:
        print("No energy data available for plotting")
        return
    
    # Create plot
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    # Energy per operation
    colors = ['#2ecc71' if 'Kyber' in alg else '#3498db' for alg in algorithms]
    ax1.barh(algorithms, energies, color=colors)
    ax1.set_xlabel('Energy per Operation (mJ)')
    ax1.set_title('Energy Consumption Comparison')
    ax1.grid(True, alpha=0.3, axis='x')
    
    # Battery impact (assuming 3000 mAh battery)
    profiler = EnergyProfiler()
    battery_impacts = []
    for energy in energies:
        impact = profiler.estimate_battery_impact(energy)
        battery_impacts.append(impact['operations_per_full_battery'])
    
    ax2.barh(algorithms, battery_impacts, color=colors)
    ax2.set_xlabel('Operations per Full Battery (3000 mAh)')
    ax2.set_title('Battery Life Impact')
    ax2.grid(True, alpha=0.3, axis='x')
    
    plt.tight_layout()
    plt.savefig(output_path / 'energy_comparison.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"✓ Energy comparison plot saved: {output_path / 'energy_comparison.png'}")
