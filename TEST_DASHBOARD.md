# 🧪 Test Your Dashboard

## Quick Test (5 Minutes)

### Step 1: Install Dependencies
```bash
pip install streamlit plotly pandas numpy
```

### Step 2: Launch Dashboard
```bash
# Windows
launch_dashboard.bat

# Linux/Mac
chmod +x launch_dashboard.sh
./launch_dashboard.sh

# Or manually
streamlit run src/dashboard/streamlit_app.py
```

### Step 3: Create Test Data
If you don't have CSV files yet, create a test file:

**test_data.csv**:
```csv
algorithm,operation,median_us,mean_us,throughput_ops_per_sec
Kyber512,KeyGen,15.5,16.2,64516
Kyber512,Encap,18.3,19.1,54644
Kyber512,Decap,19.2,20.0,52083
Kyber768,KeyGen,20.4,21.3,49020
Kyber768,Encap,24.8,25.6,40323
Kyber768,Decap,25.9,26.8,38610
Kyber1024,KeyGen,28.1,29.2,35587
Kyber1024,Encap,33.4,34.5,29940
Kyber1024,Decap,34.8,36.0,28736
Dilithium2,KeyGen,35.2,36.5,28409
Dilithium2,Sign,42.8,44.2,23310
Dilithium2,Verify,18.6,19.3,53763
Dilithium3,KeyGen,45.1,46.8,22173
Dilithium3,Sign,58.3,60.2,17153
Dilithium3,Verify,24.2,25.1,41322
Dilithium5,KeyGen,68.4,70.8,14620
Dilithium5,Sign,89.7,92.5,11152
Dilithium5,Verify,35.8,37.1,27855
RSA-2048,KeyGen,150.3,152.1,6653
RSA-2048,Encrypt,45.2,46.8,22124
RSA-2048,Decrypt,2850.5,2901.3,351
RSA-3072,KeyGen,420.8,435.2,2299
RSA-3072,Encrypt,78.4,81.2,12755
RSA-3072,Decrypt,9245.3,9512.8,108
ECDSA-P256,KeyGen,125.6,130.2,7952
ECDSA-P256,Sign,138.4,143.1,7223
ECDSA-P256,Verify,245.8,254.3,3932
```

Save this as `test_data.csv` in your project root.

### Step 4: Upload and Test
1. Dashboard opens at http://localhost:8501
2. Click **"Browse files"** in sidebar
3. Upload `test_data.csv`
4. Explore all 5 tabs:
   - ✅ Performance
   - ✅ Battery Consumption
   - ✅ Cost Analysis
   - ✅ Comparison Table
   - ✅ Export Data

### Step 5: Try Configuration
**Battery Settings**:
- Set battery to 3000 mAh
- Set CPU power to 15W
- See battery impact update

**Cost Settings**:
- Set operations to 1,000,000/day
- Set cost to $0.10/kWh
- See annual costs

**Filters**:
- Toggle PQC/Classical/Hybrid
- Watch charts update in real-time

---

## Expected Results

### Performance Tab
- Bar charts showing latency by algorithm
- Separate facets for each operation
- Color-coded by type (green=ML-KEM, blue=ML-DSA, red=Classical)

### Battery Consumption Tab
- 4 charts showing:
  1. Energy per operation (mJ)
  2. Operations per battery (millions)
  3. Battery drain per 1000 ops (%)
  4. Continuous hours (at 1 op/sec)
- Green box: Most efficient algorithm
- Red box: Least efficient algorithm

### Cost Analysis Tab
- 2 charts showing:
  1. Annual cost (USD)
  2. Annual energy (kWh)
- Cost insights with best/worst algorithms

### Comparison Table
- Sortable table with all algorithms
- Average metrics
- Security levels

### Export Tab
- Download buttons for:
  - Filtered benchmark data
  - Battery analysis
  - Cost analysis

---

## Troubleshooting

### Dashboard won't start
```bash
# Check Streamlit version
streamlit --version

# Reinstall if needed
pip install --upgrade streamlit plotly

# Check for port conflicts
netstat -ano | findstr :8501  # Windows
lsof -i :8501                 # Linux/Mac
```

### No data showing
- ✅ Verify CSV has required columns: `algorithm`, `operation`, `median_us`
- ✅ Check filters aren't excluding all data
- ✅ Look for error messages in terminal

### Charts look wrong
- ✅ Ensure latency is in microseconds (not milliseconds)
- ✅ Check for NaN or null values in CSV
- ✅ Verify algorithm names are consistent

### Battery/Cost numbers seem off
- ✅ Adjust CPU power setting (mobile: 2-5W, laptop: 15-45W)
- ✅ Check battery capacity (smartphone: 3000-5000 mAh)
- ✅ Verify operations/day is realistic

---

## Success Criteria

✅ Dashboard launches without errors  
✅ CSV file uploads successfully  
✅ All 5 tabs display content  
✅ Charts are interactive (zoom, hover)  
✅ Filters update charts in real-time  
✅ Battery metrics calculate correctly  
✅ Cost metrics calculate correctly  
✅ Export buttons download CSV files  
✅ Configuration sliders work  
✅ Insights boxes show best/worst algorithms  

---

## Next Steps

### For Your Thesis
1. **Run real benchmarks** to generate actual data
2. **Upload results** to dashboard
3. **Take screenshots** for thesis
4. **Export data** for analysis
5. **Practice demo** for defense

### For Defense
1. **Prepare demo script**: What to show and in what order
2. **Test on presentation laptop**: Ensure it works
3. **Have backup screenshots**: In case of technical issues
4. **Prepare talking points**: Explain battery/cost methodology
5. **Practice Q&A**: Be ready to adjust parameters live

---

## Demo Script for Defense

**Opening (30 seconds)**:
> "I've developed an interactive dashboard to analyze the benchmark results. 
> Let me demonstrate its capabilities."

**Performance Tab (1 minute)**:
> "Here we see latency comparison across all algorithms. Notice ML-KEM 
> operations are significantly faster than RSA. The interactive nature 
> allows us to zoom in on specific algorithms."

**Battery Tab (2 minutes)**:
> "A unique contribution of this work is battery consumption analysis. 
> As you can see, ML-KEM-768 can perform over 400 million operations 
> on a standard smartphone battery. This makes PQC practical for mobile 
> deployment."

**Cost Tab (1 minute)**:
> "For data center deployments, the annual energy cost is minimal - 
> under $10 for 1 million daily operations. This demonstrates PQC is 
> economically viable."

**Interactive Demo (1 minute)**:
> "I can adjust parameters in real-time. Let me change the battery 
> capacity to show IoT device impact... and here's the cost for 
> higher operation volumes."

**Closing (30 seconds)**:
> "The dashboard also allows exporting all processed data for further 
> analysis. This tool makes the research accessible and actionable."

**Total: ~6 minutes** (perfect for thesis defense)

---

## Tips for Impressive Demo

1. **Smooth transitions**: Know where each feature is
2. **Explain methodology**: Briefly mention energy = power × time
3. **Show interactivity**: Zoom, hover, filter in real-time
4. **Highlight uniqueness**: "Most PQC papers don't include battery analysis"
5. **Be confident**: You built this, you know it well
6. **Have backup**: Screenshots if demo fails

---

**Your dashboard is ready! Test it now and prepare for an impressive thesis defense!** 🎓✨
