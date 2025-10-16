"""
Interactive PQC Benchmark Dashboard with Battery Consumption Analysis
Built with Streamlit for easy deployment and visualization
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import math
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Page configuration
st.set_page_config(
    page_title="PQC Benchmark Dashboard",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
    }
</style>
""", unsafe_allow_html=True)


# Battery consumption calculator
class BatteryCalculator:
    """Calculate battery consumption metrics from benchmark data."""
    
    @staticmethod
    def estimate_energy_per_op(latency_us, cpu_power_w=15):
        """
        Estimate energy per operation based on latency.
        
        Args:
            latency_us: Operation latency in microseconds
            cpu_power_w: Average CPU power consumption in watts (default: 15W)
        
        Returns:
            Energy in millijoules
        """
        # Energy (J) = Power (W) × Time (s)
        time_s = latency_us / 1_000_000
        energy_j = cpu_power_w * time_s
        energy_mj = energy_j * 1000
        return energy_mj
    
    @staticmethod
    def calculate_battery_impact(energy_per_op_mj, battery_mah=3000, voltage=3.7):
        """
        Calculate battery impact metrics.
        
        Args:
            energy_per_op_mj: Energy per operation in millijoules
            battery_mah: Battery capacity in mAh
            voltage: Battery voltage in volts
        
        Returns:
            Dictionary with battery metrics
        """
        # Battery capacity in joules
        battery_j = (battery_mah / 1000) * voltage * 3600

        # Guard against zero or negative energy input
        if energy_per_op_mj is None or (isinstance(energy_per_op_mj, float) and (math.isnan(energy_per_op_mj) or energy_per_op_mj < 0)):
            energy_per_op_mj = 0.0

        # Operations per full battery (handle zero energy => infinite ops)
        if energy_per_op_mj == 0:
            ops_per_battery = float('inf')
        else:
            ops_per_battery = battery_j / (energy_per_op_mj / 1000)

        # Battery drain percentage per operation
        if battery_j > 0:
            drain_percent = (energy_per_op_mj / 1000) / battery_j * 100
        else:
            drain_percent = 0.0

        # Cap extremely large values for stable visualization
        MAX_OPS = 1e12  # 1 trillion ops cap for display purposes
        if not math.isfinite(ops_per_battery) or ops_per_battery > MAX_OPS:
            ops_per_battery = MAX_OPS

        # Hours of continuous operation (assuming 1 op/sec)
        hours_continuous = ops_per_battery / 3600

        return {
            'ops_per_battery': ops_per_battery,
            'drain_per_op_percent': drain_percent,
            'drain_per_1000_ops_percent': drain_percent * 1000,
            'hours_continuous_1ops': hours_continuous,
            'battery_capacity_j': battery_j
        }
    
    @staticmethod
    def calculate_datacenter_cost(energy_per_op_mj, ops_per_day=1_000_000, cost_per_kwh=0.10):
        """Calculate data center energy costs."""
        # Daily energy
        energy_per_day_j = (energy_per_op_mj / 1000) * ops_per_day
        energy_per_day_kwh = energy_per_day_j / 3_600_000
        
        # Costs
        cost_per_day = energy_per_day_kwh * cost_per_kwh
        cost_per_year = cost_per_day * 365
        
        return {
            'energy_kwh_per_day': energy_per_day_kwh,
            'energy_kwh_per_year': energy_per_day_kwh * 365,
            'cost_usd_per_day': cost_per_day,
            'cost_usd_per_year': cost_per_year
        }


def load_data(uploaded_files):
    """Load and combine CSV files with robust encoding fallbacks."""
    dataframes = []

    # Encodings to try in order
    encodings = ['utf-8', 'utf-8-sig', 'cp1252', 'latin1']

    for file in uploaded_files:
        loaded = False
        last_err = None
        # Streamlit UploadedFile can be read multiple times by resetting pointer
        for enc in encodings:
            try:
                file.seek(0)
                df = pd.read_csv(file, encoding=enc)
                dataframes.append(df)
                loaded = True
                break
            except Exception as e:
                last_err = e
                continue

        if not loaded:
            # Final attempt with errors='replace'
            try:
                file.seek(0)
                df = pd.read_csv(file, encoding='latin1', on_bad_lines='skip')
                dataframes.append(df)
                loaded = True
                st.warning(f"Loaded {getattr(file, 'name', 'file')} with fallback encoding (latin1) and skipped bad lines.")
            except Exception as e:
                st.error(f"Error loading {getattr(file, 'name', 'file')}: {last_err or e}")

    if dataframes:
        combined_df = pd.concat(dataframes, ignore_index=True)
        return combined_df
    return None


def prepare_data(df):
    """Prepare and clean data for visualization."""
    # Ensure required columns exist
    required_cols = ['algorithm', 'operation']
    if not all(col in df.columns for col in required_cols):
        return None
    
    # Add algorithm type
    df['type'] = df['algorithm'].apply(lambda x: 
        'ML-KEM' if 'Kyber' in str(x) or 'ML-KEM' in str(x)
        else 'ML-DSA' if 'Dilithium' in str(x) or 'ML-DSA' in str(x)
        else 'Classical' if any(c in str(x) for c in ['RSA', 'ECDSA'])
        else 'Hybrid' if '+' in str(x)
        else 'Other'
    )
    
    # Add security level
    df['security_level'] = df['algorithm'].apply(lambda x:
        'Level 1' if any(s in str(x) for s in ['512', '2048', 'P-256'])
        else 'Level 3' if any(s in str(x) for s in ['768', '3072', 'P-384'])
        else 'Level 5' if any(s in str(x) for s in ['1024', '4096', 'P-521'])
        else 'Unknown'
    )
    
    return df


def create_latency_comparison(df):
    """Create interactive latency comparison chart."""
    # Group by algorithm and operation
    if 'median_us' in df.columns:
        latency_col = 'median_us'
    elif 'mean_us' in df.columns:
        latency_col = 'mean_us'
    else:
        return None
    
    fig = px.bar(
        df,
        x='algorithm',
        y=latency_col,
        color='type',
        facet_col='operation',
        title='Algorithm Performance Comparison',
        labels={latency_col: 'Latency (μs)', 'algorithm': 'Algorithm'},
        color_discrete_map={
            'ML-KEM': '#2ecc71',
            'ML-DSA': '#3498db',
            'Classical': '#e74c3c',
            'Hybrid': '#f39c12'
        },
        height=500
    )
    
    fig.update_xaxes(tickangle=45)
    fig.update_layout(showlegend=True)
    
    return fig


def create_battery_consumption_chart(df, battery_mah, cpu_power):
    """Create battery consumption visualization."""
    calc = BatteryCalculator()
    
    # Calculate energy and battery impact for each row
    battery_data = []
    
    for _, row in df.iterrows():
        if 'median_us' in df.columns:
            latency = row['median_us']
        elif 'mean_us' in df.columns:
            latency = row['mean_us']
        else:
            continue
        
        energy_mj = calc.estimate_energy_per_op(latency, cpu_power)
        battery_impact = calc.calculate_battery_impact(energy_mj, battery_mah)
        
        battery_data.append({
            'algorithm': row['algorithm'],
            'operation': row['operation'],
            'type': row['type'],
            'energy_mj': energy_mj,
            'ops_per_battery': battery_impact['ops_per_battery'],
            'hours_continuous': battery_impact['hours_continuous_1ops'],
            'drain_per_1000_ops': battery_impact['drain_per_1000_ops_percent']
        })
    
    battery_df = pd.DataFrame(battery_data)
    
    # Create subplots
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=(
            'Energy per Operation',
            'Operations per Full Battery',
            'Battery Drain per 1000 Operations',
            'Continuous Operation Hours (1 op/sec)'
        ),
        specs=[[{"type": "bar"}, {"type": "bar"}],
               [{"type": "bar"}, {"type": "bar"}]]
    )
    
    # Color mapping
    color_map = {
        'ML-KEM': '#2ecc71',
        'ML-DSA': '#3498db',
        'Classical': '#e74c3c',
        'Hybrid': '#f39c12'
    }
    
    # Group by type for consistent coloring
    for algo_type in battery_df['type'].unique():
        type_data = battery_df[battery_df['type'] == algo_type]
        color = color_map.get(algo_type, '#95a5a6')
        
        # Energy per operation
        fig.add_trace(
            go.Bar(
                x=type_data['algorithm'] + ' - ' + type_data['operation'],
                y=type_data['energy_mj'],
                name=algo_type,
                marker_color=color,
                showlegend=True,
                legendgroup=algo_type
            ),
            row=1, col=1
        )
        
        # Operations per battery
        fig.add_trace(
            go.Bar(
                x=type_data['algorithm'] + ' - ' + type_data['operation'],
                y=type_data['ops_per_battery'] / 1_000_000,  # Convert to millions
                name=algo_type,
                marker_color=color,
                showlegend=False,
                legendgroup=algo_type
            ),
            row=1, col=2
        )
        
        # Battery drain per 1000 ops
        fig.add_trace(
            go.Bar(
                x=type_data['algorithm'] + ' - ' + type_data['operation'],
                y=type_data['drain_per_1000_ops'],
                name=algo_type,
                marker_color=color,
                showlegend=False,
                legendgroup=algo_type
            ),
            row=2, col=1
        )
        
        # Continuous hours
        fig.add_trace(
            go.Bar(
                x=type_data['algorithm'] + ' - ' + type_data['operation'],
                y=type_data['hours_continuous'],
                name=algo_type,
                marker_color=color,
                showlegend=False,
                legendgroup=algo_type
            ),
            row=2, col=2
        )
    
    # Update axes
    fig.update_xaxes(tickangle=45)
    fig.update_yaxes(title_text="Energy (mJ)", row=1, col=1)
    fig.update_yaxes(title_text="Operations (Millions)", row=1, col=2)
    fig.update_yaxes(title_text="Battery Drain (%)", row=2, col=1)
    fig.update_yaxes(title_text="Hours", row=2, col=2)
    
    fig.update_layout(
        height=800,
        title_text=f"Battery Consumption Analysis ({battery_mah} mAh, {cpu_power}W CPU)",
        showlegend=True
    )
    
    return fig, battery_df


def create_cost_analysis(df, ops_per_day, cost_per_kwh, cpu_power):
    """Create data center cost analysis."""
    calc = BatteryCalculator()
    
    cost_data = []
    
    for _, row in df.iterrows():
        if 'median_us' in df.columns:
            latency = row['median_us']
        elif 'mean_us' in df.columns:
            latency = row['mean_us']
        else:
            continue
        
        energy_mj = calc.estimate_energy_per_op(latency, cpu_power)
        cost_impact = calc.calculate_datacenter_cost(energy_mj, ops_per_day, cost_per_kwh)
        
        cost_data.append({
            'algorithm': row['algorithm'],
            'operation': row['operation'],
            'type': row['type'],
            'cost_per_day': cost_impact['cost_usd_per_day'],
            'cost_per_year': cost_impact['cost_usd_per_year'],
            'energy_kwh_per_year': cost_impact['energy_kwh_per_year']
        })
    
    cost_df = pd.DataFrame(cost_data)
    
    # Create visualization
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Annual Energy Cost (USD)', 'Annual Energy Consumption (kWh)')
    )
    
    color_map = {
        'ML-KEM': '#2ecc71',
        'ML-DSA': '#3498db',
        'Classical': '#e74c3c',
        'Hybrid': '#f39c12'
    }
    
    for algo_type in cost_df['type'].unique():
        type_data = cost_df[cost_df['type'] == algo_type]
        color = color_map.get(algo_type, '#95a5a6')
        
        fig.add_trace(
            go.Bar(
                x=type_data['algorithm'] + ' - ' + type_data['operation'],
                y=type_data['cost_per_year'],
                name=algo_type,
                marker_color=color,
                showlegend=True,
                legendgroup=algo_type
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Bar(
                x=type_data['algorithm'] + ' - ' + type_data['operation'],
                y=type_data['energy_kwh_per_year'],
                name=algo_type,
                marker_color=color,
                showlegend=False,
                legendgroup=algo_type
            ),
            row=1, col=2
        )
    
    fig.update_xaxes(tickangle=45)
    fig.update_yaxes(title_text="Cost (USD)", row=1, col=1)
    fig.update_yaxes(title_text="Energy (kWh)", row=1, col=2)
    
    fig.update_layout(
        height=500,
        title_text=f"Data Center Cost Analysis ({ops_per_day:,} ops/day @ ${cost_per_kwh}/kWh)",
        showlegend=True
    )
    
    return fig, cost_df


def create_comparison_table(df):
    """Create algorithm comparison table."""
    # Aggregate by algorithm
    if 'median_us' in df.columns:
        latency_col = 'median_us'
    elif 'mean_us' in df.columns:
        latency_col = 'mean_us'
    else:
        return None
    
    # Build aggregation dict only with existing columns
    agg = {latency_col: 'mean'}
    has_throughput = 'throughput_ops_per_sec' in df.columns
    if has_throughput:
        agg['throughput_ops_per_sec'] = 'mean'

    grouped = df.groupby(['algorithm', 'type', 'security_level']).agg(agg).reset_index()

    # Rename columns and ensure consistent output schema
    rename_map = {latency_col: 'Avg Latency (μs)'}
    if has_throughput:
        rename_map['throughput_ops_per_sec'] = 'Avg Throughput'

    comparison = grouped.rename(columns=rename_map)

    # Add missing throughput column if not present
    if 'Avg Throughput' not in comparison.columns:
        comparison['Avg Throughput'] = np.nan

    # Reorder columns
    comparison = comparison[['algorithm', 'type', 'security_level', 'Avg Latency (μs)', 'Avg Throughput']]
    comparison.columns = ['Algorithm', 'Type', 'Security Level', 'Avg Latency (μs)', 'Avg Throughput']

    return comparison


# Main app
def main():
    st.markdown('<h1 class="main-header">🔐 PQC Benchmark Dashboard</h1>', unsafe_allow_html=True)
    st.markdown("**Interactive Analysis of Post-Quantum Cryptography Performance & Battery Consumption**")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # File upload
        st.subheader("📁 Data Upload")
        uploaded_files = st.file_uploader(
            "Upload CSV files",
            type=['csv'],
            accept_multiple_files=True,
            help="Upload benchmark result CSV files"
        )
        
        # Battery settings
        st.subheader("🔋 Battery Settings")
        battery_mah = st.slider(
            "Battery Capacity (mAh)",
            min_value=1000,
            max_value=10000,
            value=3000,
            step=500,
            help="Typical smartphone: 3000-5000 mAh"
        )
        
        cpu_power = st.slider(
            "CPU Power (Watts)",
            min_value=1,
            max_value=50,
            value=15,
            step=1,
            help="Mobile: 1-5W, Laptop: 15-45W, Server: 50-150W"
        )
        
        # Cost settings
        st.subheader("💰 Cost Settings")
        ops_per_day = st.number_input(
            "Operations per Day",
            min_value=1000,
            max_value=100_000_000,
            value=1_000_000,
            step=100_000,
            format="%d"
        )
        
        cost_per_kwh = st.number_input(
            "Electricity Cost ($/kWh)",
            min_value=0.01,
            max_value=1.0,
            value=0.10,
            step=0.01,
            format="%.2f"
        )
        
        # Filter options
        st.subheader("🔍 Filters")
        show_classical = st.checkbox("Show Classical Algorithms", value=True)
        show_pqc = st.checkbox("Show PQC Algorithms", value=True)
        show_hybrid = st.checkbox("Show Hybrid Schemes", value=True)
    
    # Main content
    if not uploaded_files:
        st.info("👆 Please upload CSV files from the sidebar to begin analysis")
        
        # Show example
        st.subheader("📊 Expected CSV Format")
        example_df = pd.DataFrame({
            'algorithm': ['Kyber768', 'Dilithium3', 'RSA-3072'],
            'operation': ['KeyGen', 'Sign', 'KeyGen'],
            'median_us': [20.5, 45.2, 150.3],
            'mean_us': [21.1, 46.8, 152.1],
            'throughput_ops_per_sec': [48780, 21413, 6653]
        })
        st.dataframe(example_df)
        
        st.markdown("""
        ### 📝 How to Use
        1. **Upload CSV files** containing benchmark results
        2. **Configure battery and cost settings** in the sidebar
        3. **Explore visualizations** across different tabs
        4. **Export results** for your thesis or reports
        
        ### 🎯 Features
        - 📈 **Performance Analysis**: Compare algorithm latency and throughput
        - 🔋 **Battery Impact**: Estimate mobile device battery consumption
        - 💰 **Cost Analysis**: Calculate data center energy costs
        - 📊 **Interactive Charts**: Zoom, filter, and export visualizations
        - 📥 **Data Export**: Download processed results as CSV
        """)
        return
    
    # Load data
    df = load_data(uploaded_files)
    
    if df is None or df.empty:
        st.error("❌ No valid data found in uploaded files")
        return
    
    # Prepare data
    df = prepare_data(df)
    
    if df is None:
        st.error("❌ Data missing required columns (algorithm, operation)")
        return
    
    # Apply filters
    filter_types = []
    if show_pqc:
        filter_types.extend(['ML-KEM', 'ML-DSA'])
    if show_classical:
        filter_types.append('Classical')
    if show_hybrid:
        filter_types.append('Hybrid')
    
    df_filtered = df[df['type'].isin(filter_types)]
    
    # Summary metrics
    st.header("📊 Summary Metrics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Algorithms", df_filtered['algorithm'].nunique())
    with col2:
        st.metric("Total Operations", len(df_filtered))
    with col3:
        if 'median_us' in df_filtered.columns:
            avg_latency = df_filtered['median_us'].mean()
            st.metric("Avg Latency", f"{avg_latency:.2f} μs")
    with col4:
        if 'throughput_ops_per_sec' in df_filtered.columns:
            avg_throughput = df_filtered['throughput_ops_per_sec'].mean()
            st.metric("Avg Throughput", f"{avg_throughput:,.0f} ops/s")
    
    # Tabs for different analyses
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📈 Performance", 
        "🔋 Battery Consumption", 
        "💰 Cost Analysis",
        "📊 Comparison Table",
        "📥 Export Data"
    ])
    
    with tab1:
        st.subheader("Algorithm Performance Comparison")
        fig_latency = create_latency_comparison(df_filtered)
        if fig_latency:
            st.plotly_chart(fig_latency, use_container_width=True)
        else:
            st.warning("⚠️ Insufficient data for performance visualization")
    
    with tab2:
        st.subheader("Battery Consumption Analysis")
        st.markdown(f"""
        **Configuration**: {battery_mah} mAh battery, {cpu_power}W CPU power  
        **Assumptions**: Energy = Power × Time (based on operation latency)
        """)
        
        fig_battery, battery_df = create_battery_consumption_chart(df_filtered, battery_mah, cpu_power)
        st.plotly_chart(fig_battery, use_container_width=True)
        
        # Battery insights
        st.subheader("🔍 Battery Insights")
        best_battery = battery_df.loc[battery_df['ops_per_battery'].idxmax()]
        worst_battery = battery_df.loc[battery_df['ops_per_battery'].idxmin()]
        
        col1, col2 = st.columns(2)
        with col1:
            st.success(f"""
            **Most Efficient**: {best_battery['algorithm']} - {best_battery['operation']}  
            - {best_battery['ops_per_battery']:,} operations per battery  
            - {best_battery['hours_continuous']:.1f} hours continuous (1 op/sec)
            """)
        with col2:
            st.error(f"""
            **Least Efficient**: {worst_battery['algorithm']} - {worst_battery['operation']}  
            - {worst_battery['ops_per_battery']:,} operations per battery  
            - {worst_battery['hours_continuous']:.1f} hours continuous (1 op/sec)
            """)
    
    with tab3:
        st.subheader("Data Center Cost Analysis")
        st.markdown(f"""
        **Configuration**: {ops_per_day:,} operations/day @ ${cost_per_kwh}/kWh  
        **CPU Power**: {cpu_power}W
        """)
        
        fig_cost, cost_df = create_cost_analysis(df_filtered, ops_per_day, cost_per_kwh, cpu_power)
        st.plotly_chart(fig_cost, use_container_width=True)
        
        # Cost insights
        st.subheader("💡 Cost Insights")
        best_cost = cost_df.loc[cost_df['cost_per_year'].idxmin()]
        worst_cost = cost_df.loc[cost_df['cost_per_year'].idxmax()]
        
        col1, col2 = st.columns(2)
        with col1:
            st.success(f"""
            **Most Cost-Effective**: {best_cost['algorithm']} - {best_cost['operation']}  
            - ${best_cost['cost_per_year']:.2f}/year  
            - {best_cost['energy_kwh_per_year']:.2f} kWh/year
            """)
        with col2:
            st.error(f"""
            **Most Expensive**: {worst_cost['algorithm']} - {worst_cost['operation']}  
            - ${worst_cost['cost_per_year']:.2f}/year  
            - {worst_cost['energy_kwh_per_year']:.2f} kWh/year
            """)
        
        # Total cost comparison
        total_cost = cost_df['cost_per_year'].sum()
        total_energy = cost_df['energy_kwh_per_year'].sum()
        st.info(f"""
        **Total Annual Cost** (all algorithms): ${total_cost:.2f}  
        **Total Annual Energy**: {total_energy:.2f} kWh
        """)
    
    with tab4:
        st.subheader("Algorithm Comparison Table")
        comparison_df = create_comparison_table(df_filtered)
        if comparison_df is not None:
            st.dataframe(comparison_df, use_container_width=True)
        else:
            st.warning("⚠️ Insufficient data for comparison table")
    
    with tab5:
        st.subheader("Export Processed Data")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**📊 Filtered Benchmark Data**")
            csv_benchmark = df_filtered.to_csv(index=False)
            st.download_button(
                label="Download Benchmark CSV",
                data=csv_benchmark,
                file_name="filtered_benchmark_data.csv",
                mime="text/csv"
            )
        
        with col2:
            st.markdown("**🔋 Battery Analysis Data**")
            if 'battery_df' in locals():
                csv_battery = battery_df.to_csv(index=False)
                st.download_button(
                    label="Download Battery Analysis CSV",
                    data=csv_battery,
                    file_name="battery_analysis.csv",
                    mime="text/csv"
                )
        
        st.markdown("**💰 Cost Analysis Data**")
        if 'cost_df' in locals():
            csv_cost = cost_df.to_csv(index=False)
            st.download_button(
                label="Download Cost Analysis CSV",
                data=csv_cost,
                file_name="cost_analysis.csv",
                mime="text/csv"
            )
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>🎓 PQC Benchmark Dashboard | Arab Open University | 2024-2025</p>
        <p>Built with Streamlit & Plotly</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
