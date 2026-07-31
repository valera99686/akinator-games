@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Akinator Igor - RAWG import

if not exist rawg_key.txt (
  type nul > rawg_key.txt
  echo Get a FREE RAWG key at https://rawg.io/apidocs
  echo Paste ONLY the key into the opened rawg_key.txt, save it, then run this file again.
  start "" https://rawg.io/apidocs
  start "" notepad rawg_key.txt
  pause
  exit /b
)

echo Importing games from RAWG...
py import_games.py rawg 8000

echo.
echo Done. Press any key to close.
pause >nul
