# Start Voice Assistant.ps1
# Launches the assistant with detailed logging and microphone status checks

$scriptPath = "$PSScriptRoot\voice-assistant\main.py"
$workingDir = "$PSScriptRoot\voice-assistant"

# Log startup details
Write-Host "`n🚀 Starting Voice Assistant..." -ForegroundColor Cyan
Write-Host "Working Directory: $workingDir" -ForegroundColor Green
Write-Host "Python Environment: .venv" -ForegroundColor Green

# Check if venv is activated
$venvPath = "$workingDir\.venv\Scripts\python.exe"
if (-not (Test-Path $venvPath)) {
    Write-Error "❌ Virtual environment not found. Activate .venv first."
    exit 1
}

# Check environment variables for ASR
$stt_model = $env:STT_MODEL
$stt_device = $env:STT_DEVICE
$vad_mode = $env:VAD_MODE
$wake_mode = $env:WAKE_MODE

Write-Host "`n🔧 Environment Variables:" -ForegroundColor Yellow
Write-Host "STT_MODEL: $stt_model" -ForegroundColor Gray
Write-Host "STT_DEVICE: $stt_device" -ForegroundColor Gray
Write-Host "VAD_MODE: $vad_mode" -ForegroundColor Gray
Write-Host "WAKE_MODE: $wake_mode" -ForegroundColor Gray

# Validate required variables
if ([string]::IsNullOrWhiteSpace($stt_model)) {
    Write-Warning "⚠️ STT_MODEL not set. Using default (default)."
    $stt_model = "default"
}
if ([string]::IsNullOrWhiteSpace($stt_device)) {
    Write-Warning "⚠️ STT_DEVICE not set. Using default (auto)."
    $stt_device = "auto"
}
if ([string]::IsNullOrWhiteSpace($vad_mode)) {
    Write-Warning "⚠️ VAD_MODE not set. Using default (auto)."
    $vad_mode = "auto"
}
if ([string]::IsNullOrWhiteSpace($wake_mode)) {
    Write-Warning "⚠️ WAKE_MODE not set. Using default (auto)."
    $wake_mode = "auto"
}

# Launch the assistant
Write-Host "`n✅ Launching assistant with:" -ForegroundColor Green
Write-Host "  Model: $stt_model" -ForegroundColor Green
Write-Host "  Device: $stt_device" -ForegroundColor Green
Write-Host "  VAD: $vad_mode" -ForegroundColor Green
Write-Host "  Wake Mode: $wake_mode" -ForegroundColor Green

Start-Process -FilePath $venvPath -ArgumentList "voice-assistant/main.py" -WorkingDirectory $workingDir -Wait -ErrorAction Stop
Write-Host "`n✅ Assistant launched successfully!" -ForegroundColor Green
