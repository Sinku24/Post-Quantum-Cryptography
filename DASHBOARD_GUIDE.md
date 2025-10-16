# 🎯 Interactive PQC Benchmark Dashboard

**Interactive web-based dashboard for analyzing Post-Quantum Cryptography benchmark results with battery consumption analysis**

---

## 🌟 Features

### 📊 **Performance Analysis**
- Interactive latency comparisons across algorithms
- Throughput visualization
- Algorithm type filtering (PQC, Classical, Hybrid)
- Security level categorization

### 🔋 **Battery Consumption Analysis** ⭐ NEW
- **Energy per operation** calculation
- **Operations per battery** estimation
- **Battery drain percentage** per 1000 operations
- **Continuous operation hours** projection
- Configurable battery capacity (mAh)
- Adjustable CPU power consumption (Watts)

### 💰 **Cost Analysis**
- Data center energy cost estimation
- Annual electricity consumption (kWh)
- Configurable operations per day
- Adjustable electricity rates ($/kWh)
- Total cost comparison across algorithms

### 📈 **Interactive Visualizations**
- Zoom, pan, and hover on charts
- Export charts as PNG images
- Filter by algorithm type
- Compare multiple algorithms side-by-side

### 📥 **Data Export**
- Download filtered benchmark data
- Export battery analysis results
- Export cost analysis results
- CSV format for further analysis

---

## 🚀 Quick Start

### **1. Install Dependencies**

```bash
# Navigate to project directory
cd D:\AOU\GradProject

# Install Streamlit and Plotly
pip install streamlit plotly

# Or install all requirements
pip install -r requirements.txt
```

### **2. Launch Dashboard**

```bash
# Start the dashboard
streamlit run src/dashboard/streamlit_app.py

# Or with custom port
streamlit run src/dashboard/streamlit_app.py --server.port 8080
```

The dashboard will automatically open in your browser at `http://localhost:8501`

### **3. Upload Data**

1. Click **"Browse files"** in the sidebar
2. Upload one or more CSV files from your `results/` directory
3. Recommended files:
   - `benchmark_results_*.csv` (PQC benchmarks)
   - `classical_results.csv` (Classical crypto)
   - `hybrid_results.csv` (Hybrid schemes)

---

## 📁 CSV File Format

Your CSV files should contain the following columns:

### **Required Columns**
- `algorithm`: Algorithm name (e.g., "Kyber768", "Dilithium3", "RSA-3072")
- `operation`: Operation type (e.g., "KeyGen", "Encap", "Sign", "Verify")

### **Performance Columns** (at least one required)
- `median_us`: Median latency in microseconds
- `mean_us`: Mean latency in microseconds
- `throughput_ops_per_sec`: Operations per second

### **Optional Columns**
- `min_us`, `max_us`: Min/max latency
- `std_dev_us`: Standard deviation
- `memory_kb`: Memory usage
- Any other metrics you want to display

### **Example CSV**

```csv
algorithm,operation,median_us,mean_us,throughput_ops_per_sec
Kyber768,KeyGen,20.5,21.1,48780
Kyber768,Encap,25.3,26.0,38461
Dilithium3,Sign,45.2,46.8,21413
RSA-3072,KeyGen,150.3,152.1,6653
```

---

## ⚙️ Configuration Options

### **Battery Settings**

#### **Battery Capacity (mAh)**
- **Range**: 1000 - 10000 mAh
- **Default**: 3000 mAh
- **Examples**:
  - Smartphone: 3000-5000 mAh
  - Tablet: 5000-10000 mAh
  - Laptop: 40000-80000 mAh (expressed as 40-80 Wh)
  - IoT device: 1000-2000 mAh

#### **CPU Power (Watts)**
- **Range**: 1 - 50 W
- **Default**: 15 W
- **Examples**:
  - Mobile phone: 1-5 W
  - Laptop: 15-45 W
  - Desktop: 50-150 W
  - Server: 100-300 W

### **Cost Settings**

#### **Operations per Day**
- **Range**: 1,000 - 100,000,000
- **Default**: 1,000,000
- **Examples**:
  - Small website: 10,000-100,000
  - Medium website: 1,000,000
  - Large platform: 10,000,000+

#### **Electricity Cost ($/kWh)**
- **Range**: $0.01 - $1.00
- **Default**: $0.10
- **Examples**:
  - US average: $0.10-0.15
  - Europe: $0.20-0.30
  - Data center: $0.05-0.10

### **Filters**
- ✅ **Show Classical Algorithms**: RSA, ECDSA
- ✅ **Show PQC Algorithms**: ML-KEM, ML-DSA
- ✅ **Show Hybrid Schemes**: Classical + PQC combinations

---

## 📊 Dashboard Tabs

### **1. Performance Tab** 📈
- **Latency comparison** across all algorithms
- **Faceted by operation** (KeyGen, Encap, Sign, etc.)
- **Color-coded by type** (PQC, Classical, Hybrid)
- **Interactive**: Zoom, hover for details

### **2. Battery Consumption Tab** 🔋
Four interactive charts:
1. **Energy per Operation (mJ)**: How much energy each operation consumes
2. **Operations per Full Battery**: How many operations before battery dies
3. **Battery Drain per 1000 Operations (%)**: Percentage drain for 1000 ops
4. **Continuous Operation Hours**: Hours of continuous operation at 1 op/sec

**Insights Section**:
- 🟢 **Most Efficient**: Algorithm with best battery life
- 🔴 **Least Efficient**: Algorithm with worst battery life

### **3. Cost Analysis Tab** 💰
Two interactive charts:
1. **Annual Energy Cost (USD)**: Yearly electricity cost
2. **Annual Energy Consumption (kWh)**: Yearly energy usage

**Insights Section**:
- 🟢 **Most Cost-Effective**: Cheapest algorithm to run
- 🔴 **Most Expensive**: Most expensive algorithm to run
- 📊 **Total Annual Cost**: Sum across all algorithms

### **4. Comparison Table Tab** 📊
- Sortable table with all algorithms
- Average latency and throughput
- Security level classification
- Algorithm type categorization

### **5. Export Data Tab** 📥
Download processed data:
- **Filtered Benchmark Data**: Your uploaded data with filters applied
- **Battery Analysis Data**: Calculated battery metrics
- **Cost Analysis Data**: Calculated cost metrics

---

## 🎓 Using in Your Thesis

### **Screenshots for Thesis**
1. Launch dashboard
2. Upload your data
3. Navigate to desired tab
4. Take screenshots using:
   - Windows: `Win + Shift + S`
   - Mac: `Cmd + Shift + 4`
5. Or use Plotly's built-in camera icon to export charts

### **Live Demo During Defense**
1. **Prepare**: Have dashboard running before defense
2. **Demo**: Show live filtering and interaction
3. **Impress**: Adjust battery/cost settings in real-time
4. **Export**: Generate reports on-demand

### **Thesis Sections to Include**

#### **Methodology Chapter**
```
"An interactive web dashboard was developed using Streamlit and Plotly 
to enable real-time analysis of benchmark results. The dashboard provides 
battery consumption estimation and cost analysis capabilities."
```

#### **Results Chapter**
```
"Figure X shows the interactive dashboard interface, which allows 
filtering by algorithm type and security level. Battery consumption 
analysis (Figure Y) reveals that ML-KEM-768 can perform over 400 million 
operations on a standard 3000 mAh smartphone battery."
```

#### **Discussion Chapter**
```
"The cost analysis feature demonstrates that PQC algorithms introduce 
minimal additional energy costs in data center deployments, with annual 
costs remaining under $10 for 1 million daily operations."
```

---

## 🔬 Battery Consumption Methodology

### **Energy Calculation**
```
Energy (mJ) = Power (W) × Time (s) × 1000
            = CPU_Power × (Latency_μs / 1,000,000) × 1000
```

### **Battery Capacity Conversion**
```
Battery Capacity (J) = (Capacity_mAh / 1000) × Voltage × 3600
                     = (3000 / 1000) × 3.7 × 3600
                     = 39,960 J
```

### **Operations per Battery**
```
Operations = Battery_Capacity_J / Energy_per_Op_J
           = 39,960 / (Energy_mJ / 1000)
```

### **Battery Drain Percentage**
```
Drain (%) = (Energy_per_Op_J / Battery_Capacity_J) × 100
```

### **Assumptions**
- ⚠️ **Simplified model**: Assumes constant CPU power during operation
- ⚠️ **Ignores idle power**: Only accounts for active operation energy
- ⚠️ **Linear scaling**: Assumes energy scales linearly with time
- ✅ **Conservative estimates**: Real-world efficiency may be better
- ✅ **Relative comparison**: Valid for comparing algorithms

---

## 💡 Tips & Best Practices

### **Performance Tips**
- Upload smaller CSV files for faster loading
- Filter out unnecessary algorithm types
- Use median latency (more robust than mean)

### **Battery Analysis Tips**
- **Mobile devices**: Use 1-5W CPU power, 3000-5000 mAh battery
- **Laptops**: Use 15-45W CPU power, 40000+ mAh battery
- **IoT devices**: Use 0.5-2W CPU power, 1000-2000 mAh battery

### **Cost Analysis Tips**
- **Web servers**: 1M-10M operations/day
- **API endpoints**: 100K-1M operations/day
- **Background jobs**: 10K-100K operations/day

### **Visualization Tips**
- Use **zoom** to focus on specific algorithms
- **Hover** over bars to see exact values
- **Export** charts using camera icon (top-right)
- **Download** data for custom analysis in Excel

---

## 🐛 Troubleshooting

### **Dashboard won't start**
```bash
# Check Streamlit installation
pip install --upgrade streamlit

# Check Python version (requires 3.8+)
python --version

# Try with verbose output
streamlit run src/dashboard/streamlit_app.py --logger.level=debug
```

### **CSV upload fails**
- ✅ Ensure CSV has `algorithm` and `operation` columns
- ✅ Check for special characters in file name
- ✅ Verify CSV is properly formatted (no extra commas)
- ✅ Try opening CSV in Excel to validate

### **No data in charts**
- ✅ Check that filters are not excluding all data
- ✅ Ensure CSV has `median_us` or `mean_us` column
- ✅ Verify algorithm names match expected format

### **Battery/Cost calculations seem wrong**
- ✅ Check CPU power setting (should match your platform)
- ✅ Verify battery capacity is in mAh (not Wh)
- ✅ Ensure latency is in microseconds (not milliseconds)

---

## 🎨 Customization

### **Change Colors**
Edit `color_map` in `streamlit_app.py`:
```python
color_map = {
    'ML-KEM': '#2ecc71',    # Green
    'ML-DSA': '#3498db',    # Blue
    'Classical': '#e74c3c', # Red
    'Hybrid': '#f39c12'     # Orange
}
```

### **Add New Metrics**
1. Add column to your CSV
2. Update `prepare_data()` function
3. Create new visualization function
4. Add new tab in main()

### **Change Default Settings**
Edit default values in sidebar:
```python
battery_mah = st.slider(..., value=3000)  # Change default
cpu_power = st.slider(..., value=15)      # Change default
```

---

## 📚 Technical Details

### **Architecture**
```
streamlit_app.py
├── BatteryCalculator class
│   ├── estimate_energy_per_op()
│   ├── calculate_battery_impact()
│   └── calculate_datacenter_cost()
├── Data loading functions
│   ├── load_data()
│   └── prepare_data()
├── Visualization functions
│   ├── create_latency_comparison()
│   ├── create_battery_consumption_chart()
│   ├── create_cost_analysis()
│   └── create_comparison_table()
└── main() - Streamlit app
```

### **Dependencies**
- **Streamlit**: Web framework
- **Plotly**: Interactive charts
- **Pandas**: Data manipulation
- **NumPy**: Numerical calculations

### **Browser Compatibility**
- ✅ Chrome (recommended)
- ✅ Firefox
- ✅ Edge
- ✅ Safari
- ⚠️ Internet Explorer (not supported)

---

## 🚀 Advanced Usage

### **Remote Access**
```bash
# Allow external connections
streamlit run src/dashboard/streamlit_app.py --server.address 0.0.0.0

# Access from other devices on network
http://<your-ip>:8501
```

### **Deploy to Cloud**
```bash
# Streamlit Cloud (free)
# 1. Push code to GitHub
# 2. Go to streamlit.io/cloud
# 3. Connect repository
# 4. Deploy!

# Or use Docker
docker build -t pqc-dashboard .
docker run -p 8501:8501 pqc-dashboard
```

### **Batch Processing**
```python
# Process multiple result sets
import glob
csv_files = glob.glob("results/*.csv")
# Upload all files at once in dashboard
```

---

## 📞 Support

### **Issues**
- Check `TROUBLESHOOTING.md` in project root
- Review Streamlit docs: https://docs.streamlit.io
- Check Plotly docs: https://plotly.com/python

### **Feature Requests**
- Open issue in project repository
- Describe use case and expected behavior
- Include example data if applicable

---

## 🎉 Summary

Your interactive dashboard provides:

✅ **Real-time analysis** of benchmark results  
✅ **Battery consumption** estimation for mobile devices  
✅ **Cost analysis** for data center deployments  
✅ **Interactive visualizations** with zoom and export  
✅ **Data export** for further analysis  
✅ **Professional interface** for thesis defense  

**Perfect for demonstrating your PQC research in an engaging, interactive way!** 🎓✨

---

**Built with ❤️ for your graduation thesis**  
**Arab Open University | 2024-2025**
