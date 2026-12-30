@echo off
chcp 65001 >nul
title VZCap Gen
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Python not found. Install Python 3 and tick "Add to PATH".
    pause
    exit /b 1
)
echo Starting VZCap Gen...
python main.py
echo.
echo Stopped.
pause
