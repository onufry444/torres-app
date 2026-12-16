@echo off
cd /d "%~dp0"
title Torres App 2.0 - Optional engines
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" -B install_engines.py
) else (
  py -3 -B install_engines.py
)
pause
