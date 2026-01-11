# Voice Assistant RTX

A local, privacy-focused voice assistant powered by NVIDIA RTX GPUs, running entirely on your machine with no cloud dependencies.

## ✨ Features

- **🎤 Speech-to-Text**: Faster-Whisper with CUDA acceleration
- **🔊 Text-to-Speech**: Kokoro TTS (primary) with Windows SAPI fallback
- **🧠 LLM**: Ollama-only (no LangChain dependencies)
- **👂 Wake Word Detection**: OpenWakeWord (ONNX-based)
- **📸 Vision**: Screenshot analysis capabilities
- **🎨 Rich Console**: Beautiful startup sequence with progress indicators
- **🔔 Audio Feedback**: Sound cues for all major events

## 🚀 Quick Start

### Prerequisites

1. **Python 3.10+**
2. **NVIDIA GPU** with CUDA support (recommended, but CPU works too)
3. **Ollama** running locally at `http://localhost:11434`
   ```powershell
   # Install Ollama from https://ollama.ai
   # Pull a model (e.g., mistral)
   ollama pull mistral:7b
   ```

### Installation

#### Step 1: Python Environment

```powershell
# Navigate to the project
cd voice-assistant

# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1  # PowerShell
# OR
venv\Scripts\activate.bat    # CMD

# Install Python dependencies
pip install -r requirements.txt
```

#### Step 2: Install espeak-ng (Required for Kokoro TTS)

**Option A: Using Chocolatey (Recommended)**
```powershell
choco install espeak-ng
```

**Option B: Manual Installation**
1. Download from: https://github.com/espeak-ng/espeak-ng/releases
2. Run the installer
3. Add to PATH if not done automatically

**Note:** Without espeak-ng, TTS will be disabled but all other features will work.

#### Step 3: Verify Installation

```powershell
# Test the system
python main.py

# You should see:
# ✅ TTS Engine Ready (Kokoro + Windows SAPI fallback)
# ✅ Whisper STT Ready (base.en)
# ✅ Audio Input Ready
# ✅ Wake Word Engine Ready
# ✅ Vision Handler Ready
# ✅ Ollama Connected (mistral:7b)
```

### Configuration

The `config.yaml` file contains all settings:

- **Mode**: `hotkey` or `wake` (wake word)
- **STT Profiles**: `fast`, `medium`, `advanced` (Whisper model sizes)
- **LLM Profiles**: `fast` (7B), `medium` (13B-20B), `advanced` (30B+)
- **TTS Voice**: `af_heart`, `am_adam`, `bf_emma`, etc.

### Running

**Quick Start (Easiest):**
```powershell
# Double-click or run:
.\start.bat         # CMD/PowerShell
# OR
.\start.ps1         # PowerShell
```

**Manual Start:**
```powershell
# Basic startup
python main.py

# With specific model profile
python main.py --profile medium

# With specific mode
python main.py --mode hotkey

# Force CPU instead of GPU
python main.py --device cpu
```

### Interactive Configuration

After startup, you'll see:
1. **Hotkey Reference** - All available commands displayed
2. **5-Second Config Window** - Press 'C' to:
   - Change TTS voice (11 voices available)
   - More options coming soon
3. If you don't press 'C', the assistant starts normally

## ⚙️ Customization

### Changing Hotkeys
Edit `config.yaml` to customize hotkeys:
```yaml
hotkeys:
  conversation: "ctrl+f2"    # Change to your preference
  dictation: "ctrl+f1"
  ai_typing: "ctrl+f3"
  screen_ai: "ctrl+f4"
  reset: "ctrl+f8"
  exit: "escape"
```

### Changing TTS Voice
**Option 1: Interactive (at startup)**
- Press 'C' within 5 seconds of startup
- Select from 11 available voices

**Option 2: Manual (in config.yaml)**
```yaml
tts:
  voice: "af_heart"  # Change to: af_bella, am_adam, bf_emma, etc.
```

**Available Voices:**
- Female American: `af_heart`, `af_bella`, `af_nicole`, `af_sarah`, `af_sky`
- Male American: `am_adam`, `am_michael`
- Female British: `bf_emma`, `bf_isabella`
- Male British: `bm_george`, `bm_lewis`

### Customizing Audio Feedback
Replace WAV files in the root directory:
- `start.wav` - Startup/wake sound
- `stop.wav` - Recording complete
- `shutter.wav` - Screenshot captured
- `error.wav` - Error occurred

## 🎯 Model Profiles

### STT (Speech-to-Text)
- **fast**: `tiny.en` - Fastest, lower accuracy
- **medium**: `base.en` - Balanced (default)
- **advanced**: `large-v3` - Best accuracy, slower

### LLM (via Ollama)
- **fast**: `mistral:7b` - Quick responses
- **medium**: `mixtral:8x7b` - Better reasoning
- **advanced**: `qwen2.5:32b` - Highest quality

## 🎨 Architecture

```
main.py                     # Entry point
src/
  ├── pipeline.py           # Main orchestration with boot sequence
  ├── llm_client.py         # Direct Ollama HTTP client (no LangChain)
  ├── tts_service.py        # Unified TTS (Kokoro + Windows fallback)
  ├── kokoro_tts.py         # Kokoro TTS engine
  ├── wakeword.py           # OpenWakeWord listener
  ├── audio_utils.py        # Audio recording with VAD
  ├── vision.py             # Screenshot capabilities
  └── config_loader.py      # YAML configuration
```

## 🔧 Key Improvements (Recent Refactor)

### ✅ Removed Dependencies
- ❌ LangChain (all packages removed)
- ❌ tiktoken
- ✅ Direct Ollama API calls via `requests`

### ✅ Enhanced Startup Experience
- 🎨 Rich console with progress bars
- 🔊 Audio cues (start.wav, stop.wav, error.wav, shutter.wav)
- 🗣️ TTS announcements for each component
- ⚡ Async initialization

### ✅ Streamlined Configuration
- 3-tier model profiles (fast/medium/advanced)
- Clear CLI arguments
- Audio feedback settings

## 🎵 Audio Feedback

Place these WAV files in the root directory:
- `start.wav` - Played on wake word / recording start
- `stop.wav` - Played when recording completes
- `shutter.wav` - Played on screenshot capture
- `error.wav` - Played on errors

## 🐛 Troubleshooting

### Ollama Connection Failed
```bash
# Make sure Ollama is running
ollama serve

# Test connection
curl http://localhost:11434/api/tags
```

### Kokoro TTS Not Working
```bash
# Install espeak-ng
choco install espeak-ng

# Or download from: https://github.com/espeak-ng/espeak-ng/releases
```

### CUDA Not Detected
```bash
# Check CUDA availability
python -c "import torch; print(torch.cuda.is_available())"

# Fall back to CPU
python main.py --device cpu
```

### Wake Word Not Detecting
- Adjust sensitivity in `config.yaml` (0.0 to 1.0)
- Check microphone permissions
- Test with different wake word models

## 📝 License

See LICENSE file for details.

## 🙏 Credits

- **Faster-Whisper**: OpenAI Whisper optimized for speed
- **Kokoro TTS**: High-quality open-weight TTS
- **OpenWakeWord**: Privacy-focused wake word detection
- **Ollama**: Local LLM inference
- **Rich**: Beautiful terminal formatting
