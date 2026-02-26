@echo off
echo Starting Bharat-Grid AI Dashboard...
echo.
echo Dashboard will open in your browser at http://localhost:8501
echo Press Ctrl+C to stop
echo.
python -m streamlit run run_dashboard.py --server.headless true
