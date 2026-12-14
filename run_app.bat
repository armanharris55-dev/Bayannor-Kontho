@echo off
rem Run Bayannor Kontho directly from source (after RUN_ME.bat has created the .venv once), for quick testing.
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run RUN_ME.bat first.
  pause
  exit /b
)
".venv\Scripts\python.exe" main.py
