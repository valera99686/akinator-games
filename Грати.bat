@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Akinator Igor (3D)

echo Checking dependencies (ursina, pillow)...
py -m pip install -q -r requirements.txt

echo Starting the game...
py main.py

if errorlevel 1 (
  echo.
  echo An error occurred. Press any key to close.
  pause >nul
)
