@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  py -3.11 -m venv .venv || python -m venv .venv
)
.venv\Scripts\python.exe -c "import openpyxl, reportlab, defusedxml" 2>nul || .venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto failed
.venv\Scripts\python.exe server.py
if not errorlevel 1 exit /b
:failed
pause
