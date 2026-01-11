@echo off
title Voice Assistant (RTX)
color 0B

:: FORCE the use of the local .venv Python
:: This ignores Conda, System Python, and everything else.
if exist ".venv\Scripts\python.exe" (
    echo [LAUNCHER] Starting Assistant using isolated environment...
    .venv\Scripts\python.exe main.py
) else (
    echo [ERROR] Environment not found!
    echo Please run 'install.bat' first.
    pause
)

:: Keep window open if it crashes so you can read the error
if %errorlevel% neq 0 pause