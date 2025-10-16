#!/bin/bash

echo "========================================"
echo "  PQC Benchmark Dashboard Launcher"
echo "========================================"
echo ""

# Check if Streamlit is installed
if ! python3 -c "import streamlit" 2>/dev/null; then
    echo "[ERROR] Streamlit not installed!"
    echo ""
    echo "Installing Streamlit and Plotly..."
    pip3 install streamlit plotly
    echo ""
fi

echo "Starting dashboard..."
echo ""
echo "Dashboard will open in your browser at:"
echo "http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop the dashboard"
echo "========================================"
echo ""

streamlit run src/dashboard/streamlit_app.py
