@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Akinator Igor - Import games

echo Importing games from the internet (FreeToGame + Wikidata)...
echo This can take a minute. If Wikidata is busy it retries automatically.
py import_games.py %*

echo.
echo Done. Press any key to close.
pause >nul
