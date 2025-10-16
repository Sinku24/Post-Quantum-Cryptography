# Quick Start Guide - Enhanced PQC Benchmark Suite

## 🚀 Run Complete Analysis (3 Steps)

### Step 1: Rebuild Docker Image
```powershell
cd D:\AOU\GradProject
docker build -t pqc-benchmark .
```

### Step 2: Run Full Benchmark
```powershell
# Windows PowerShell
.\run_full_analysis.ps1

# Or directly with Docker
docker run -v ${PWD}/results:/app/results pqc-benchmark
```

### Step 3: Review Results
```powershell
# Open results folder
explorer results

# Key files to check:
# - recommendation_report.txt (start here!)
# - statistical_analysis_report.txt
# - plots/*.png (all visualizations)
```

---

## 📊 What You Get

### 1. Data Files (Excel + CSV)
- **benchmark_report_*.xlsx** - Main results with multiple sheets
- **statistical_analysis.xlsx** - CI, variance, comparisons
- **recommendations.xlsx** - Use-case matrix
- **comparison_table_*.xlsx** - Pivot tables

### 2. Text Reports
- **recommendation_report.txt** - Algorithm selection guide ⭐ **START HERE**
- **statistical_analysis_report.txt** - Statistical metrics
- **summary_*.txt** - Quick overview

### 3. Standard Plots (5 files)
- `kem_latency.png` - ML-KEM operation latencies
- `signature_latency.png` - ML-DSA operation latencies
- `key_sizes.png` - Key and artifact sizes
- `throughput.png` - Operations per second
- `memory_usage.png` - Memory consumption

### 4. Advanced Plots (5 files)
- `kem_vs_dsa_comparison.png` - Side-by-side comparison ⭐
- `security_level_comparison.png` - Performance vs security ⭐
- `memory_heatmap.png` - Color-coded memory usage
- `confidence_intervals.png` - Statistical rigor
- `variance_analysis.png` - Performance stability

---

## 🎯 For Your Thesis

### Results Section
**Include these plots:**
1. `kem_latency.png` + `signature_latency.png`
2. `security_level_comparison.png` (4-panel analysis)
3. `confidence_intervals.png` (shows measurement quality)

**Include these tables:**
- From `statistical_analysis.xlsx`: CI_95 sheet
- From `comparison_table_*.xlsx`: Latency comparison

### Discussion Section
**Reference:**
- `recommendation_report.txt` - Use-case recommendations
- Trade-off analysis table
- Security level guidelines

### Appendix
**Include:**
- Full benchmark results from `benchmark_report_*.xlsx`
- System information
- All plots from `plots/` folder

---

## 🔍 Understanding the Recommendations

### Quick Decision Tree

**For IoT/Embedded devices:**
- Use **ML-KEM-512** + **ML-DSA-44**
- Why: Smallest memory, fastest, compact keys

**For Web Servers:**
- Use **ML-KEM-768** + **ML-DSA-65** ⭐ **RECOMMENDED DEFAULT**
- Why: Best balance of security and performance

**For High-Security (Government/Finance):**
- Use **ML-KEM-1024** + **ML-DSA-87**
- Why: Maximum security, future-proof

**For Mobile Apps:**
- Use **ML-KEM-768** + **ML-DSA-65**
- Why: Good battery efficiency, acceptable latency

---

## 📈 Key Metrics Explained

### Latency (μs)
- **Lower is better**
- Typical range: 50-200 μs for KeyGen
- Impact: User experience, connection setup time

### Throughput (ops/sec)
- **Higher is better**
- Typical range: 5,000-20,000 ops/sec
- Impact: Server capacity, concurrent connections

### Memory (KB)
- **Lower is better**
- Typical range: 128-256 KB
- Impact: Resource usage, scalability

### Key Sizes (bytes)
- **Smaller is better**
- Public keys: 800-2600 bytes
- Signatures: 2400-4600 bytes
- Impact: Network bandwidth, storage

### Coefficient of Variation (CV%)
- **Lower is better**
- < 5%: High stability
- 5-10%: Medium stability
- \> 10%: Low stability
- Impact: Predictability, reliability

---

## 🛠️ Troubleshooting

### Issue: Docker build fails
```powershell
# Clean Docker cache
docker system prune -a
docker build --no-cache -t pqc-benchmark .
```

### Issue: No plots generated
```powershell
# Check if matplotlib backend is set
docker run -it pqc-benchmark python3 -c "import matplotlib; print(matplotlib.get_backend())"
```

### Issue: Missing results files
```powershell
# Check Docker volume mounting
docker run -v ${PWD}/results:/app/results pqc-benchmark ls -la /app/results
```

### Issue: Import errors
```powershell
# Rebuild with fresh dependencies
docker build --no-cache -t pqc-benchmark .
```

---

## 📚 Documentation

- **ENHANCEMENTS_SUMMARY.md** - What's new (2 min read)
- **docs/ADVANCED_FEATURES.md** - Detailed guide (15 min read)
- **README.md** - Full project documentation

---

## ⚡ Quick Commands

```powershell
# Run with custom iterations
docker run -v ${PWD}/results:/app/results pqc-benchmark python src/main.py benchmark -i 500

# Run only KEM benchmarks
docker run -v ${PWD}/results:/app/results pqc-benchmark python src/main.py benchmark --kem-only

# Run only DSA benchmarks
docker run -v ${PWD}/results:/app/results pqc-benchmark python src/main.py benchmark --sig-only

# Run tests
docker run -it pqc-benchmark pytest tests/ -v

# Interactive shell
docker run -it pqc-benchmark bash
```

---

## 📊 Expected Runtime

- **Full benchmark** (1000 iterations): 10-30 minutes
- **Quick test** (100 iterations): 2-5 minutes
- **Single algorithm**: 1-3 minutes

**Progress indicators:**
- You'll see real-time output for each algorithm
- Plots generate after all benchmarks complete
- Reports generate last

---

## ✅ Success Checklist

After running, verify you have:
- [ ] 5 Excel files in `results/`
- [ ] 3 text reports in `results/`
- [ ] 10 PNG plots in `results/plots/`
- [ ] recommendation_report.txt is readable
- [ ] Plots display correctly

**If all checked:** You're ready to integrate into your thesis! 🎉

---

## 🎓 Next Steps

1. **Read** `recommendation_report.txt` (5 min)
2. **Review** plots in `results/plots/` (10 min)
3. **Open** Excel files for detailed data (15 min)
4. **Select** plots for your thesis Results section
5. **Write** Discussion section using recommendations
6. **Include** statistical analysis for rigor

**Need help?** Check `docs/ADVANCED_FEATURES.md` for detailed explanations.

---

## 🌟 Pro Tips

1. **Run multiple times** to verify consistency
2. **Compare results** across different hardware
3. **Use Excel pivot tables** for custom analysis
4. **Cite NIST FIPS 203/204** in your references
5. **Include system info** in your methodology section
6. **Discuss trade-offs** not just raw numbers
7. **Reference liboqs version** for reproducibility

**Good luck with your graduation project!** 🚀
