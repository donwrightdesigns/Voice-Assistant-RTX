# Voice Assistant RTX - Hotkey Testing Guide

## ✅ Implementation Complete

The hotkey system has been successfully ported from `assistant.py` to the new `pipeline.py` architecture with the following enhancements:

### What's Been Added

1. **Complete Hotkey System**
   - Push-to-talk functionality with 4 modes
   - Global hotkeys work in any application
   - Threaded audio recording with queue-based event handling
   - Proper cleanup on exit

2. **Comprehensive Logging**
   - File-based logs in `logs/` directory (timestamp-based filenames)
   - Console output with Rich formatting
   - Captures all events: keypresses, audio events, transcriptions, LLM calls, errors

3. **Audio Feedback Integration**
   - start.wav - plays when you press hotkey
   - stop.wav - plays when you release hotkey
   - error.wav - plays on errors
   - shutter.wav - plays for screen captures

4. **State Management**
   - Audio frame buffering
   - Recording flag tracking
   - Mode-specific processing

## 🎮 Hotkey Reference

| Hotkey | Mode | Description |
|--------|------|-------------|
| **Ctrl+F2** | Conversation | AI responds with voice |
| **Ctrl+F1** | Dictation | Types what you say |
| **Ctrl+F3** | AI Typing | AI types a response |
| **Ctrl+F4** | Screen AI | AI sees screen + responds |
| **Ctrl+F8** | Reset | Clears conversation history |
| **Escape** | Exit | Shuts down gracefully |

## 🧪 Testing Procedure

### Step 1: Start the System

```powershell
# From project root
.\start.ps1
```

Or:

```powershell
cd J:\TOOLS\voice-assistant-rtx\voice-assistant
.\venv\Scripts\python.exe -m src.pipeline
```

### Step 2: Boot Sequence

Watch for these milestones:
- ✅ TTS Engine Ready (Kokoro + Windows SAPI fallback)
- ✅ Whisper STT Ready (base.en)
- ✅ Audio Input Ready
- ✅ Wake Word Engine Ready
- ✅ Vision Handler Ready
- ✅ Ollama Connected (mistral:7b)
- 🎹 "Hotkey mode active - ready for input!"

### Step 3: Skip Configuration Menu

- You'll see: "Press 'C' within 5 seconds to configure settings..."
- Just wait 5 seconds (or press Enter)
- Configuration menu is optional

### Step 4: Test Conversation Mode (Ctrl+F2)

1. **Press and hold** Ctrl+F2
2. You should hear **start.wav** play
3. Console shows: "🎤 Recording (conversation)..."
4. **Speak clearly**: "Hello, how are you?"
5. **Release** Ctrl+F2
6. You should hear **stop.wav** play
7. Console shows: "Processing..."
8. Watch for:
   - Transcription appears
   - "Thinking..."
   - AI response streams to console
   - AI speaks response via TTS

### Step 5: Test Dictation Mode (Ctrl+F1)

1. Open a text editor (Notepad, VS Code, etc.)
2. Click inside the text field
3. **Press and hold** Ctrl+F1
4. **Speak**: "This is a test of dictation mode."
5. **Release** Ctrl+F1
6. Text should appear at cursor position

### Step 6: Test AI Typing Mode (Ctrl+F3)

1. Keep text editor open
2. **Press and hold** Ctrl+F3
3. **Speak**: "Write a short haiku about coding"
4. **Release** Ctrl+F3
5. AI-generated haiku should be typed at cursor

### Step 7: Test Screen AI Mode (Ctrl+F4)

1. Open a browser or application with visual content
2. **Press and hold** Ctrl+F4
3. **Speak**: "What do you see on my screen?"
4. **Release** Ctrl+F4
5. AI should describe what's visible (requires vision model)

### Step 8: Test Reset (Ctrl+F8)

1. **Press** Ctrl+F8 (don't need to hold)
2. Console shows: "Conversation reset"
3. TTS says: "Conversation reset."
4. Previous context is cleared

### Step 9: Exit (Escape)

1. **Press** Escape
2. Console shows: "Shutting down..."
3. Clean exit with resource cleanup

## 📋 Expected Log Output

Check `logs/voice_assistant_YYYYMMDD_HHMMSS.log`:

```
2025-12-29 06:05:49 | voice_assistant | INFO | Pipeline initialized
2025-12-29 06:05:49 | voice_assistant | INFO | Starting pipeline
2025-12-29 06:06:23 | voice_assistant | INFO | Starting hotkey mode
2025-12-29 06:06:23 | voice_assistant | INFO | Audio recorder initialized
2025-12-29 06:06:23 | voice_assistant | DEBUG | Frame reader thread started
2025-12-29 06:06:23 | voice_assistant | INFO | Audio frame reader started
2025-12-29 06:06:23 | voice_assistant | INFO | Keyboard listener started
```

When you press a hotkey:
```
2025-12-29 06:10:15 | voice_assistant | INFO | Hotkey activated: conversation
2025-12-29 06:10:18 | voice_assistant | INFO | Hotkey released: conversation
2025-12-29 06:10:18 | voice_assistant | INFO | Processing audio for mode: conversation
2025-12-29 06:10:18 | voice_assistant | DEBUG | Transcribing audio...
2025-12-29 06:10:19 | voice_assistant | INFO | Transcription: hello how are you
2025-12-29 06:10:19 | voice_assistant | DEBUG | Conversation mode: processing interaction
2025-12-29 06:10:19 | voice_assistant | INFO | User input: hello how are you
2025-12-29 06:10:20 | voice_assistant | INFO | LLM response: I'm doing well, thank you for asking!
```

## 🐛 Troubleshooting

### No Audio Feedback

**Problem**: You don't hear start.wav or stop.wav
**Solution**: 
- Check that WAV files exist in project root
- Verify `audio_feedback.enabled: true` in config.yaml
- Check logs for "Sound not found" warnings

### Hotkeys Not Responding

**Problem**: Pressing hotkeys does nothing
**Solution**:
- Check logs for "pynput not available" error
- Install pynput: `pip install pynput`
- Verify you're in hotkey mode (not wake word mode)
- Check Task Manager - ensure no other app is blocking global hotkeys

### No Transcription

**Problem**: Audio records but transcription is empty
**Solution**:
- Check microphone levels in Windows
- Test microphone with: "Start" → "Sound Recorder"
- Verify Whisper model loaded (check boot sequence)
- Check logs for transcription errors

### Dictation/AI Typing Not Working

**Problem**: Text doesn't appear in cursor position
**Solution**:
- Ensure text field is focused/active
- Check logs for "Keyboard controller not available"
- Try clicking in text field before pressing hotkey
- Test with Notepad first (simplest target)

### Screen AI Not Working

**Problem**: Screen AI mode doesn't see screen
**Solution**:
- Verify vision model supports images (mistral:7b doesn't - use llava or bakllava)
- Check logs for screenshot capture errors
- Install pyautogui: `pip install pyautogui pillow`
- Check that `screenshot.enabled: true` in config

### Ollama Errors

**Problem**: "Cannot reach Ollama server"
**Solution**:
- Ensure Ollama is running: `ollama serve`
- Test connection: `curl http://localhost:11434/api/tags`
- Check if model is pulled: `ollama list`
- Pull model if missing: `ollama pull mistral:7b`

## 📊 Performance Notes

- **Conversation Mode**: ~2-4 seconds (transcription + LLM + TTS)
- **Dictation Mode**: ~1-2 seconds (transcription only)
- **AI Typing Mode**: ~2-4 seconds (transcription + LLM)
- **Screen AI Mode**: ~3-5 seconds (screenshot + transcription + vision LLM)

## 🎯 Success Criteria

You've successfully tested the hotkey system when:

- ✅ All 6 components initialize without errors
- ✅ Hotkey controls display correctly
- ✅ Conversation mode records, transcribes, and responds
- ✅ Audio feedback (start/stop sounds) plays
- ✅ Dictation types transcription at cursor
- ✅ Reset clears conversation history
- ✅ Escape exits cleanly
- ✅ Logs capture all events

## 🚀 Next Steps

Once hotkeys are verified working:

1. **Tune Performance**: Adjust profiles in config.yaml
   - Fast: tiny.en (Whisper) + mistral:7b (Ollama)
   - Medium: base.en + mixtral:8x7b
   - Advanced: large-v3 + qwen2.5:32b

2. **Customize Hotkeys**: Edit config.yaml if you prefer different keys

3. **Add Wake Word Mode**: Implement Porcupine/OpenWakeWord integration

4. **Create Custom Prompts**: Modify system_prompt in config.yaml

5. **Test with Vision Models**: Switch to llava/bakllava for screen AI

## 📝 Reporting Issues

If you encounter issues, gather this info:

1. **Log file**: `logs/voice_assistant_YYYYMMDD_HHMMSS.log`
2. **Console output**: Copy full terminal output
3. **Steps to reproduce**: Exact sequence that causes issue
4. **Environment**: 
   - Python version: `python --version`
   - OS: Windows 11 (from rules)
   - GPU: RTX 4070 TI Super 16GB (from rules)
   - Ollama version: `ollama --version`

---

**Implementation Date**: December 29, 2025  
**Total Implementation Time**: <1 hour  
**Previous Total Project Time**: 12 hours (initial refactor)  
**Total Project Time**: ~13 hours
