# 🎤 Voice Assistant RTX - Easy Installation Guide

Welcome! This guide will help you install Voice Assistant RTX even if you've never used the command line before. We'll take it step by step with lots of screenshots and simple instructions.

## 🚀 Quick Install (For Beginners - Just 5 Minutes!)

### Step 1: Download Everything You Need

**Click these links to download:**
- [Python 3.12](https://www.python.org/downloads/) - Choose "Windows installer (64-bit)"
- [Ollama](https://ollama.ai/download/windows) - AI model runner
- [Voice Assistant RTX](https://github.com/yourname/voice-assistant-rtx/releases) - Download the ZIP file

### Step 2: Install Python

1. **Run the Python installer** you just downloaded
2. **Important:** Check the box that says "Add Python to PATH"
3. Click "Install Now"
4. Wait for installation to complete

### Step 3: Install Ollama

1. **Run the Ollama installer** you just downloaded
2. Follow the default installation steps
3. Ollama will start automatically

### Step 4: Extract and Setup Voice Assistant

1. **Right-click the ZIP file** you downloaded → "Extract All..."
2. **Open the extracted folder**
3. **Double-click `install.bat`** (this does all the setup for you!)

### Step 5: First Test

1. **Double-click `start.bat`**
2. If everything works, you'll see green checkmarks (✅)
3. **Press Ctrl+F2** to try voice conversation!
4. **Press Ctrl+F1** to try voice typing!

---

## 📋 Detailed Installation (For Advanced Users)

### Prerequisites Check

You'll need:
- ✅ Windows 10 or 11
- ✅ Administrator privileges (for some installations)
- ✅ Internet connection

### 1. Install Python (Required)

**Why Python?** Voice Assistant RTX is written in Python.

1. Go to https://www.python.org/downloads/
2. Click "Download Python 3.12.x"
3. Run the installer
4. **CRITICAL:** Check "Add Python to PATH" during installation
5. Click "Install Now"

**Verify:** Open Command Prompt and type `python --version`

### 2. Install Ollama (Required)

**Why Ollama?** Runs the AI language models locally on your computer.

1. Go to https://ollama.ai/download/windows
2. Download and run the installer
3. Ollama starts automatically

**Verify:** Open Command Prompt and type `ollama --version`

### 3. Download AI Models

Ollama needs AI models to work. Run these commands:

```cmd
# Open Command Prompt as Administrator
ollama pull mistral:7b
```

This downloads a 4GB AI model (takes 5-10 minutes).

### 4. Setup Voice Assistant RTX

**Option A: Automatic (Recommended)**

1. Download the release ZIP from GitHub
2. Extract it to a folder (like `C:\VoiceAssistant`)
3. Double-click `install.bat`
4. Wait for "Installation Complete!" message

**Option B: Manual Setup**

```cmd
# Open Command Prompt in the project folder
cd C:\path\to\voice-assistant

# Create isolated Python environment
python -m venv venv

# Activate the environment
venv\Scripts\activate.bat

# Install required packages
pip install -r requirements.txt
```

### 5. Install Text-to-Speech (Optional but Recommended)

**Why?** Makes the assistant speak responses.

**Easiest Method:**
```cmd
# Install Chocolatey first (if you don't have it)
# Then:
choco install espeak-ng
```

**Manual Method:**
1. Go to https://github.com/espeak-ng/espeak-ng/releases
2. Download `espeak-ng-X64.msi`
3. Run installer
4. Restart Command Prompt

### 6. Test Your Installation

```cmd
# Run the assistant
python main.py
```

**You should see:**
```
🎤 Voice Assistant RTX
Initializing...
✅ TTS Engine Ready (Kokoro + Windows SAPI fallback)
✅ Whisper STT Ready (base.en)
✅ Audio Input Ready
✅ Wake Word Engine Ready
✅ Vision Handler Ready
✅ Ollama Connected (mistral:7b)

System Ready - Press Ctrl+F2 for conversation!
```

## Troubleshooting

### "Cannot reach Ollama"
```powershell
# Make sure Ollama is running
ollama serve

# Check it's accessible
curl http://localhost:11434/api/tags
```

### "TTS disabled" / Kokoro not working
- Install espeak-ng (see step 4 above)
- Restart your terminal after installing
- Run `espeak-ng --version` to verify it's in PATH

### "No module named 'pyaudio'" or "webrtcvad"
```powershell
# These should be in requirements.txt, but if missing:
pip install pyaudio webrtcvad
```

### CUDA not detected
```powershell
# Check CUDA
python -c "import torch; print(torch.cuda.is_available())"

# If False, run with CPU:
python main.py --device cpu
```

### Virtual environment not activating
```powershell
# PowerShell might block scripts. Run this once:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then try activating again:
.\venv\Scripts\Activate.ps1
```

## Model Profiles

Voice Assistant RTX v2.0 uses **purpose-driven model selection** instead of generic sizes:

```powershell
# Smooth (3B) - Fast responses, light vision
python main.py --profile smooth

# Vision (8B) - Screenshot analysis, UI understanding
python main.py --profile vision

# Balanced (12B) - General intelligence, conversation
python main.py --profile balanced

# Power (24B) - Coding, reasoning, complex tasks
python main.py --profile power
```

### Recommended Ollama Models

```powershell
# Smooth profile - Fast, lightweight
ollama pull qwen2.5-vl:3b

# Vision profile - Best for screen analysis
ollama pull qwen3-vl:8b

# Balanced profile - General purpose
ollama pull gemma3:12b

# Power profile - Maximum capability
ollama pull devstral-small-2:24b
```

## What's New in This Version?

✅ **Removed** LangChain - Direct Ollama API calls  
✅ **Added** Rich console with progress bars  
✅ **Added** Audio feedback support  
✅ **Added** 3-tier model profiles  
✅ **Improved** Async architecture throughout  
✅ **Cleaned** requirements.txt (fewer dependencies)

## Next Steps

Once installed, check out:
- `README.md` - Feature overview and usage
- `config.yaml` - Customize settings
- Model profiles via `--profile` flag
- Hotkey configuration in `config.yaml`

## Getting Help

If you encounter issues:
1. Check the Troubleshooting section above
2. Verify all prerequisites are installed
3. Check that Ollama is running
4. Review console output for specific error messages