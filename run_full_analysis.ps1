# Full PQC Benchmark Suite with Advanced Analysis (PowerShell)
# Run this script to execute complete benchmark with all features

param(
    [int]$Iterations = 1000,
    [string]$OutputDir = "results"
)

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "PQC BENCHMARK SUITE - FULL ANALYSIS" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Configuration:"
Write-Host "  Iterations: $Iterations"
Write-Host "  Output: $OutputDir"
Write-Host ""

# Step 1: Clean previous results (optional)
$clean = Read-Host "Clean previous results? (y/N)"
if ($clean -eq 'y' -or $clean -eq 'Y') {
    Write-Host "Cleaning $OutputDir..." -ForegroundColor Yellow
    if (Test-Path $OutputDir) {
        Remove-Item -Path "$OutputDir\*" -Recurse -Force
    }
    Write-Host "✓ Cleaned" -ForegroundColor Green
}

# Step 2: Run benchmarks using Docker
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "STEP 1: Running Benchmarks" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

docker run -v ${PWD}/results:/app/results pqc-benchmark

# Step 3: Verify outputs
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "STEP 2: Verifying Outputs" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

function Check-File {
    param([string]$Pattern)
    $files = Get-ChildItem -Path $Pattern -ErrorAction SilentlyContinue
    if ($files) {
        Write-Host "✓ $Pattern" -ForegroundColor Green
        return $true
    } else {
        Write-Host "✗ $Pattern (MISSING)" -ForegroundColor Red
        return $false
    }
}

Write-Host ""
Write-Host "Data Files:"
Check-File "$OutputDir\benchmark_results_*.csv"
Check-File "$OutputDir\benchmark_report_*.xlsx"
Check-File "$OutputDir\comparison_table_*.xlsx"
Check-File "$OutputDir\statistical_analysis.xlsx"
Check-File "$OutputDir\recommendations.xlsx"

Write-Host ""
Write-Host "Reports:"
Check-File "$OutputDir\summary_*.txt"
Check-File "$OutputDir\statistical_analysis_report.txt"
Check-File "$OutputDir\recommendation_report.txt"

Write-Host ""
Write-Host "Standard Plots:"
Check-File "$OutputDir\plots\kem_latency.png"
Check-File "$OutputDir\plots\signature_latency.png"
Check-File "$OutputDir\plots\key_sizes.png"
Check-File "$OutputDir\plots\throughput.png"
Check-File "$OutputDir\plots\memory_usage.png"

Write-Host ""
Write-Host "Advanced Plots:"
Check-File "$OutputDir\plots\kem_vs_dsa_comparison.png"
Check-File "$OutputDir\plots\security_level_comparison.png"
Check-File "$OutputDir\plots\memory_heatmap.png"
Check-File "$OutputDir\plots\confidence_intervals.png"
Check-File "$OutputDir\plots\variance_analysis.png"

# Step 4: Display summary
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "STEP 3: Summary" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

if (Test-Path "$OutputDir\recommendation_report.txt") {
    Write-Host ""
    Write-Host "Quick Recommendations:" -ForegroundColor Yellow
    Write-Host "----------------------"
    Get-Content "$OutputDir\recommendation_report.txt" | Select-String -Pattern "IoT / Embedded" -Context 0,3
    Write-Host ""
}

# Step 5: Next steps
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "✓ ANALYSIS COMPLETE" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next Steps:"
Write-Host "  1. Review outputs in: $OutputDir\"
Write-Host "  2. Open Excel files for detailed tables"
Write-Host "  3. View plots in: $OutputDir\plots\"
Write-Host "  4. Read recommendation_report.txt for guidance"
Write-Host "  5. Insert plots into your thesis/report"
Write-Host ""
Write-Host "For detailed documentation, see:"
Write-Host "  - docs\ADVANCED_FEATURES.md"
Write-Host "  - ENHANCEMENTS_SUMMARY.md"
Write-Host ""
