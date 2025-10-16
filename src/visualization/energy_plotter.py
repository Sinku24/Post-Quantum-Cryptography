"""
Energy Consumption Visualization
Generate plots for energy profiling results.
"""

import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from pathlib import Path
from typing import List, Dict


class EnergyPlotter:
    """Generate energy consumption visualizations."""
    
    def __init__(self, output_dir: Path):
        self.output_dir = Path(output_dir)
        self.plots_dir = self.output_dir / 'plots'
        self.plots_dir.mkdir(parents=True, exist_ok=True)
        
        # Set style
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = (12, 6)
        plt.rcParams['font.size'] = 10
    
    def plot_energy_consumption(self, results: List[Dict]):
        """Plot energy consumption per operation."""
        # Filter results with energy data
        energy_results = [r for r in results if hasattr(r, 'energy_per_op_mj') and r.energy_per_op_mj is not None]
        
        if not energy_results:
            print("  ⚠️  No energy data available for plotting")
            return
        
        # Extract data
        labels = [f"{r.algorithm}\n{r.operation}" for r in energy_results]
        energies = [r.energy_per_op_mj for r in energy_results]
        
        # Color code by algorithm type
        colors = []
        for r in energy_results:
            if 'ML-KEM' in r.algorithm:
                colors.append('#2ecc71')
            elif 'ML-DSA' in r.algorithm:
                colors.append('#3498db')
            else:
                colors.append('#95a5a6')
        
        # Create plot
        fig, ax = plt.subplots(figsize=(14, 8))
        
        y_pos = np.arange(len(labels))
        bars = ax.barh(y_pos, energies, color=colors)
        
        ax.set_yticks(y_pos)
        ax.set_yticklabels(labels)
        ax.set_xlabel('Energy per Operation (mJ)', fontsize=12)
        ax.set_title('Energy Consumption Comparison', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3, axis='x')
        
        # Add value labels
        for i, (bar, energy) in enumerate(zip(bars, energies)):
            ax.text(energy + max(energies)*0.01, i, f'{energy:.3f} mJ', 
                   va='center', fontsize=9)
        
        # Add legend
        from matplotlib.patches import Patch
        legend_elements = [
            Patch(facecolor='#2ecc71', label='ML-KEM'),
            Patch(facecolor='#3498db', label='ML-DSA')
        ]
        ax.legend(handles=legend_elements, loc='lower right')
        
        plt.tight_layout()
        plt.savefig(self.plots_dir / 'energy_consumption.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"  ✓ Energy consumption plot saved")
    
    def plot_battery_impact(self, results: List[Dict], battery_mah: int = 3000):
        """Plot battery life impact."""
        from benchmarks.energy_profiler import EnergyProfiler
        
        energy_results = [r for r in results if hasattr(r, 'energy_per_op_mj') and r.energy_per_op_mj is not None]
        
        if not energy_results:
            return
        
        profiler = EnergyProfiler()
        
        # Calculate operations per battery
        labels = [f"{r.algorithm}\n{r.operation}" for r in energy_results]
        ops_per_battery = []
        
        for r in energy_results:
            impact = profiler.estimate_battery_impact(r.energy_per_op_mj, battery_mah)
            ops_per_battery.append(impact['operations_per_full_battery'] / 1_000_000)  # Convert to millions
        
        # Color code
        colors = ['#2ecc71' if 'ML-KEM' in r.algorithm else '#3498db' for r in energy_results]
        
        # Create plot
        fig, ax = plt.subplots(figsize=(14, 8))
        
        y_pos = np.arange(len(labels))
        bars = ax.barh(y_pos, ops_per_battery, color=colors)
        
        ax.set_yticks(y_pos)
        ax.set_yticklabels(labels)
        ax.set_xlabel(f'Operations per Full Battery (Millions) - {battery_mah} mAh', fontsize=12)
        ax.set_title('Battery Life Impact', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3, axis='x')
        
        # Add value labels
        for i, (bar, ops) in enumerate(zip(bars, ops_per_battery)):
            ax.text(ops + max(ops_per_battery)*0.01, i, f'{ops:.1f}M', 
                   va='center', fontsize=9)
        
        plt.tight_layout()
        plt.savefig(self.plots_dir / 'battery_impact.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"  ✓ Battery impact plot saved")
    
    def plot_datacenter_cost(self, results: List[Dict], ops_per_day: int = 1_000_000):
        """Plot data center energy cost."""
        from benchmarks.energy_profiler import EnergyProfiler
        
        energy_results = [r for r in results if hasattr(r, 'energy_per_op_mj') and r.energy_per_op_mj is not None]
        
        if not energy_results:
            return
        
        profiler = EnergyProfiler()
        
        # Calculate annual costs
        labels = [f"{r.algorithm}\n{r.operation}" for r in energy_results]
        annual_costs = []
        
        for r in energy_results:
            cost = profiler.estimate_datacenter_cost(r.energy_per_op_mj, ops_per_day)
            annual_costs.append(cost['cost_per_year_usd'])
        
        # Color code
        colors = ['#2ecc71' if 'ML-KEM' in r.algorithm else '#3498db' for r in energy_results]
        
        # Create plot
        fig, ax = plt.subplots(figsize=(14, 8))
        
        y_pos = np.arange(len(labels))
        bars = ax.barh(y_pos, annual_costs, color=colors)
        
        ax.set_yticks(y_pos)
        ax.set_yticklabels(labels)
        ax.set_xlabel(f'Annual Energy Cost (USD) - {ops_per_day:,} ops/day @ $0.10/kWh', fontsize=12)
        ax.set_title('Data Center Energy Cost', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3, axis='x')
        
        # Add value labels
        for i, (bar, cost) in enumerate(zip(bars, annual_costs)):
            ax.text(cost + max(annual_costs)*0.01, i, f'${cost:.2f}', 
                   va='center', fontsize=9)
        
        plt.tight_layout()
        plt.savefig(self.plots_dir / 'datacenter_cost.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"  ✓ Data center cost plot saved")
    
    def generate_all_energy_plots(self, results: List[Dict]):
        """Generate all energy-related plots."""
        print("\nGenerating energy consumption plots...")
        
        self.plot_energy_consumption(results)
        self.plot_battery_impact(results)
        self.plot_datacenter_cost(results)
        
        print("✓ Energy plots complete")
