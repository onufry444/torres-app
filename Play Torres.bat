@echo off
cd /d "%~dp0"
title Torres v3 New Tech
echo Keep this window open while playing. Press Ctrl+C to stop.
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" -B torres_gui.py
) else (
  py -3 -B torres_gui.py
)
if errorlevel 1 (
  echo See README.md for Python setup and native engine requirements.
  pause
)
