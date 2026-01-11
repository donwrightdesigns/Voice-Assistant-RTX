# Voice Assistant RTX - Quick Launcher (PowerShell)
# Activates venv and runs the assistant

$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptPath

& ".\venv\Scripts\Activate.ps1"
python main.py $args
