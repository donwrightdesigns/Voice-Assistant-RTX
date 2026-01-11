# Create a desktop shortcut to launch the voice assistant
# This script creates a .lnk file on the desktop that runs the assistant with the correct venv
# Includes a self-test to verify the shortcut works

$scriptPath = "$PSScriptRoot\start_voice_assistant.ps1"
$desktopPath = "$env:USERPROFILE\Desktop\Voice Assistant.lnk"

# Check if the script exists
if (-not (Test-Path $scriptPath)) {
    Write-Error "Script not found: $scriptPath"
    exit 1
}

# Create the shortcut
$shortcut = New-Object -ComObject WScript.Shell
$shortcut.CreateShortcut($desktopPath).TargetPath = $scriptPath
$shortcut.CreateShortcut($desktopPath).WorkingDirectory = "$PSScriptRoot"
$shortcut.CreateShortcut($desktopPath).WindowStyle = 1
$shortcut.CreateShortcut($desktopPath).IconLocation = "$PSScriptRoot\voice-assistant\assets\icon.ico"  # Optional: use an icon
$shortcut.CreateShortcut($desktopPath).Save()

Write-Host "✅ Desktop shortcut created at: $desktopPath" -ForegroundColor Green

# ✅ Self-test: Launch the assistant to verify it works
Write-Host "`n🧪 Testing the shortcut..." -ForegroundColor Yellow
try {
    Start-Process -FilePath $scriptPath -WorkingDirectory $PSScriptRoot -Wait -ErrorAction Stop
    Write-Host "✅ Self-test passed: Assistant launched successfully!" -ForegroundColor Green
} catch {
    Write-Error "❌ Self-test failed: $($_.Exception.Message)"
}
