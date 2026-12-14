@echo off
cd /d "%~dp0"
echo =============================================
echo       OpsInsight - WNS Portfolio Project
echo =============================================
where python >nul 2>nul
if errorlevel 1 (
  echo Python was not found. Install Python 3.10 or newer and add it to PATH.
  pause
  exit /b 1
)
python -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
pause
