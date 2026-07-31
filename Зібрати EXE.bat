@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Build AkinatorIgor EXE

echo Building EXE (takes a few minutes)...
py -m pip install -q pyinstaller
py -m PyInstaller akinator.spec --noconfirm

echo.
echo Done. EXE folder: dist\AkinatorIgor\
echo Share it: ZIP the dist\AkinatorIgor folder, people unzip and run AkinatorIgor.exe
pause >nul
