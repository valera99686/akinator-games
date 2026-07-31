@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Akinator Igor (2D)

echo Fallback 2D version. Checking dependencies...
py -m pip install -q customtkinter pillow

echo Starting...
py main_tk.py

if errorlevel 1 (
  echo.
  echo An error occurred. Press any key to close.
  pause >nul
)
