@echo off
echo ========================================
echo   PQC Benchmark Dashboard Launcher
echo ========================================
echo.

REM Check if Streamlit is installed
python -c "import streamlit" 2>nul
if errorlevel 1 (
    echo [ERROR] Streamlit not installed!
    echo.
    echo Installing Streamlit and Plotly...
    pip install streamlit plotly
    echo.
)

echo Starting dashboard...
echo.
echo Dashboard will open in your browser at:
echo http://localhost:8501
echo.
echo Press Ctrl+C to stop the dashboard
echo ========================================
echo.

streamlit run src\dashboard\streamlit_app.py

pause
