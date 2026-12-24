@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo [AUC Path Finder] Creating virtual environment...
    py -m venv .venv
    if errorlevel 1 (
        echo Could not create environment. Install Python from python.org and enable Python Launcher.
        pause
        exit /b 1
    )
)
echo [AUC Path Finder] Checking dependencies...
".venv\Scripts\python.exe" -m pip show streamlit >nul 2>&1
if errorlevel 1 (
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo Failed to install packages. Check internet connection.
        pause
        exit /b 1
    )
)
echo [AUC Path Finder] Starting at http://localhost:8501
echo Press Ctrl+C to stop the app.
".venv\Scripts\python.exe" -m streamlit run app.py
pause
