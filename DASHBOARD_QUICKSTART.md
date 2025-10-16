# 🚀 Dashboard Quick Start

## Launch in 3 Steps

### **Windows**
```bash
# Double-click this file:
launch_dashboard.bat

# Or run manually:
streamlit run src\dashboard\streamlit_app.py
```

### **Linux/Mac**
```bash
# Make executable and run:
chmod +x launch_dashboard.sh
./launch_dashboard.sh

# Or run manually:
streamlit run src/dashboard/streamlit_app.py
```

## First Time Setup

```bash
# Install dependencies
pip install streamlit plotly

# Or install all requirements
pip install -r requirements.txt
```

## Upload Your Data

1. **Click "Browse files"** in sidebar
2. **Upload CSV files** from `results/` folder:
   - `benchmark_results_*.csv`
   - `classical_results.csv`
   - `hybrid_results.csv`
   - `pqc_results.csv`

## Key Features

### 🔋 Battery Analysis
- **Configure battery**: 3000 mAh (smartphone default)
- **Set CPU power**: 15W (laptop default)
- **View metrics**:
  - Energy per operation
  - Operations per battery
  - Battery drain percentage
  - Continuous operation hours

### 💰 Cost Analysis
- **Set operations/day**: 1,000,000 (default)
- **Set electricity cost**: $0.10/kWh (US average)
- **View results**:
  - Annual energy cost
  - Annual energy consumption (kWh)
  - Cost comparison across algorithms

### 📊 Visualizations
- Interactive charts (zoom, pan, hover)
- Filter by algorithm type
- Export charts as PNG
- Download processed data as CSV

## Tips

- **Mobile device**: Battery 3000 mAh, CPU 2-5W
- **Laptop**: Battery 5000+ mAh, CPU 15-45W
- **Server**: CPU 50-150W, focus on cost analysis
- **IoT**: Battery 1000-2000 mAh, CPU 0.5-2W

## Troubleshooting

**Dashboard won't start?**
```bash
pip install --upgrade streamlit plotly
```

**No data showing?**
- Check CSV has `algorithm`, `operation`, `median_us` columns
- Verify filters aren't excluding all data

**Need help?**
- See `DASHBOARD_GUIDE.md` for full documentation
- Check example CSV format in guide

---

**Dashboard URL**: http://localhost:8501

**Stop dashboard**: Press `Ctrl+C` in terminal
