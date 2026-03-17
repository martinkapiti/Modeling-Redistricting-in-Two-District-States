@echo off
title Redistricting Dashboard

echo ============================================
echo   Modeling Redistricting in Two-District States
echo   Martin Kapiti -- September 2025
echo ============================================
echo.

echo [1/2] Installing / updating required packages...
pip install -r requirements.txt -q
if %errorlevel% neq 0 (
    echo ERROR: pip install failed. Make sure Python is installed.
    pause
    exit /b 1
)

echo [2/2] Launching the dashboard...
echo       Open your browser at http://localhost:8501
echo       Press Ctrl+C in this window to stop the app.
echo.
streamlit run app.py

pause
