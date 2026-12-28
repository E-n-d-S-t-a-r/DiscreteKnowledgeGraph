@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Please set up .venv first. See README.md.
  pause
  exit /b 1
)
echo http://127.0.0.1:8501/
".venv\Scripts\python.exe" -m frontend
if errorlevel 1 pause
