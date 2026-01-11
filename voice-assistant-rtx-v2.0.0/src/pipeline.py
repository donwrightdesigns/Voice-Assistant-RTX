#!/usr/bin/env python3
"""
Voice Assistant Pipeline - Complete async implementation
With rich console feedback, audio cues, and TTS announcements
"""

import asyncio
import threading
import sounddevice as sd
import soundfile as sf
import numpy as np
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from typing import Optional

# Internal modules
from .llm_client import OllamaClient
from .config_loader import load_config, apply_computed_defaults
from .logger import setup_logger

# Optional dependencies
try:
    from pynput import keyboard
    PYNPUT_AVAILABLE = True
except ImportError:
    PYNPUT_AVAILABLE = False

try:
    import pyautogui
    SCREENSHOT_AVAILABLE = True
except ImportError:
    SCREENSHOT_AVAILABLE = False

logger = setup_logger("voice_assistant", log_file=True)


class VoiceAssistantPipeline:
    """Main voice assistant pipeline with async boot sequence"""
    
    def __init__(self):
        # Setup console for visual feedback
        self.console = Console()
        
        # Load configuration
        self.root_dir = Path(__file__).parent.parent
        raw_config, _ = load_config(self.root_dir)
        self.config = apply_computed_defaults(raw_config)
        
        # Component placeholders
        self.tts = None
        self.stt = None
        self.wake = None
        self.audio = None
        self.llm = None
        self.vision = None
        
        # Audio feedback paths
        self.sounds = {}
        self._init_sound_paths()
        
        # Hotkey state
        self._keyboard = keyboard.Controller() if PYNPUT_AVAILABLE else None
        self._record_flag = False
        self._mode_active: Optional[str] = None
        self._frame_buffer: list[bytes] = []
        self._audio_recorder = None
        
        logger.info("Pipeline initialized")
    
    def _init_sound_paths(self):
        """Initialize audio feedback file paths"""
        if self.config.get("audio_feedback", {}).get("enabled", True):
            sound_config = self.config.get("audio_feedback", {}).get("sounds", {})
            for sound_name, filename in sound_config.items():
                sound_path = self.root_dir / filename
                if sound_path.exists():
                    self.sounds[sound_name] = sound_path
                else:
                    logger.warning(f"Sound file not found: {sound_path}")
    
    def play_sound(self, sound_name: str):
        """Play audio feedback sound (non-blocking)"""
        if sound_name in self.sounds:
            try:
                data, fs = sf.read(str(self.sounds[sound_name]))
                sd.play(data, fs, blocking=False)
                logger.debug(f"Playing sound: {sound_name}")
            except Exception as e:
                logger.debug(f"Could not play sound {sound_name}: {e}")
        else:
            logger.debug(f"Sound not found: {sound_name}")
    
    async def speak_async(self, text: str):
        """Speak text asynchronously without blocking"""
        if self.tts:
            loop = asyncio.get_running_loop()
            try:
                await loop.run_in_executor(None, self.tts.speak_direct, text)
            except Exception as e:
                logger.error(f"TTS error: {e}")
    
    def _display_controls(self):
        """Display available hotkeys and commands"""
        mode = self.config.get("mode", "hotkey").lower()
        hotkeys = self.config.get("hotkeys", {})
        
        self.console.print("[bold cyan]⌨️  Available Controls:[/bold cyan]")
        self.console.print("")
        
        if mode == "hotkey":
            self.console.print(f"  [yellow]{hotkeys.get('conversation', 'ctrl+f2')}[/yellow] - Conversation (AI responds with voice)")
            self.console.print(f"  [yellow]{hotkeys.get('dictation', 'ctrl+f1')}[/yellow] - Dictation (types what you say)")
            self.console.print(f"  [yellow]{hotkeys.get('ai_typing', 'ctrl+f3')}[/yellow] - AI Typing (AI types response)")
            self.console.print(f"  [yellow]{hotkeys.get('screen_ai', 'ctrl+f4')}[/yellow] - Screen AI (AI sees screen)")
            self.console.print(f"  [yellow]{hotkeys.get('reset', 'ctrl+f8')}[/yellow] - Reset conversation")
            self.console.print(f"  [yellow]{hotkeys.get('exit', 'escape')}[/yellow] - Exit")
        else:
            wake_mode = self.config.get("wake_mode", "openwakeword")
            self.console.print(f"  [yellow]Wake Word[/yellow] - Say wake word to activate")
            self.console.print(f"  [yellow]Ctrl+C[/yellow] - Exit")
        
        self.console.print("")
        self.console.print("[dim]To modify hotkeys, edit config.yaml[/dim]")
        self.console.print("")
    
    def _init_audio_recorder(self):
        """Initialize audio recorder for hotkey mode"""
        try:
            import pyaudio
            import webrtcvad
            
            self._pa = pyaudio.PyAudio()
            self._vad = webrtcvad.Vad(self.config.get("vad", {}).get("mode", 3))
            
            # Audio stream config
            self._audio_stream = self._pa.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=16000,
                input=True,
                frames_per_buffer=480  # 30ms at 16kHz
            )
            
            logger.info("Audio recorder initialized")
            self._audio_recorder = True
        except Exception as e:
            logger.error(f"Failed to initialize audio recorder: {e}")
            self._audio_recorder = False
    
    def _frame_reader(self):
        """Background thread that reads audio frames while recording"""
        logger.debug("Frame reader thread started")
        
        while True:
            if self._record_flag and self._audio_stream:
                try:
                    frame = self._audio_stream.read(480, exception_on_overflow=False)
                    self._frame_buffer.append(frame)
                except Exception as e:
                    logger.error(f"Frame read error: {e}")
                    break
            else:
                # Small sleep when not recording
                import time
                time.sleep(0.01)
    
    def _type_text(self, text: str):
        """Type text at cursor position"""
        if not self._keyboard:
            logger.warning("Keyboard controller not available")
            return
        
        try:
            logger.debug(f"Typing text: {text[:50]}...")
            # Wake-up keystroke
            self._keyboard.type(" ")
            import time
            time.sleep(0.02)
            # Backspace the wake space
            self._keyboard.press(keyboard.Key.backspace)
            self._keyboard.release(keyboard.Key.backspace)
            time.sleep(0.02)
            # Type the actual text
            self._keyboard.type(text)
        except Exception as e:
            logger.error(f"Typing error: {e}")
    
    def _capture_screenshot_b64(self, max_width: int = 1024) -> Optional[str]:
        """Capture screenshot and return as base64 string"""
        if not SCREENSHOT_AVAILABLE:
            logger.warning("Screenshot support not available")
            return None
        
        try:
            import base64
            import io
            from PIL import Image
            
            logger.debug("Capturing screenshot")
            img = pyautogui.screenshot()
            
            # Resize if needed
            if img.width > max_width:
                ratio = max_width / img.width
                new_size = (max_width, int(img.height * ratio))
                img = img.resize(new_size)
            
            # Convert to base64
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            b64_str = base64.b64encode(buf.getvalue()).decode("utf-8")
            
            logger.debug(f"Screenshot captured: {len(b64_str)} bytes")
            return b64_str
        except Exception as e:
            logger.error(f"Screenshot capture failed: {e}")
            return None
    
    async def _interactive_config(self) -> bool:
        """Optional interactive configuration menu"""
        self.console.print("[yellow]Press 'C' within 5 seconds to configure settings...[/yellow]")
        
        import sys
        import select
        from pynput import keyboard
        
        config_requested = {"value": False}
        
        def on_press(key):
            try:
                if hasattr(key, 'char') and key.char and key.char.lower() == 'c':
                    config_requested["value"] = True
                    return False  # Stop listener
            except:
                pass
        
        listener = keyboard.Listener(on_press=on_press)
        listener.start()
        
        # Wait 5 seconds
        await asyncio.sleep(5)
        listener.stop()
        
        return config_requested["value"]
    
    def _show_voice_menu(self) -> str:
        """Interactive voice selection menu"""
        voices = [
            "af_heart", "af_bella", "af_nicole", "af_sarah", "af_sky",
            "am_adam", "am_michael",
            "bf_emma", "bf_isabella",
            "bm_george", "bm_lewis"
        ]
        
        current_voice = self.config.get("tts", {}).get("voice", "af_heart")
        
        self.console.print("\n[bold cyan]Available Voices:[/bold cyan]")
        for i, voice in enumerate(voices, 1):
            marker = "→" if voice == current_voice else " "
            self.console.print(f"  {marker} [{i:2d}] {voice}")
        
        self.console.print("\n[yellow]Enter voice number (or press Enter to keep current):[/yellow] ", end="")
        
        try:
            choice = input().strip()
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(voices):
                    return voices[idx]
        except:
            pass
        
        return current_voice
    
    async def boot_sequence(self):
        """
        Cinematic startup sequence with progress feedback
        Loads all components and provides visual + audio + voice feedback
        """
        self.console.print(Panel.fit(
            "[bold cyan]Voice Assistant RTX[/bold cyan]",
            subtitle="Initializing...",
            border_style="cyan"
        ))
        
        # Play startup sound
        self.play_sound("startup")
        
        loop = asyncio.get_running_loop()
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            console=self.console
        ) as progress:
            
            # 1. TTS Engine (First so it can speak)
            task_tts = progress.add_task("[cyan]Loading TTS Engine...", total=100)
            try:
                from .tts_service import TextToSpeechService
                tts_voice = self.config.get("tts", {}).get("voice", "af_heart")
                self.tts = TextToSpeechService(engine="auto", voice=tts_voice)
                progress.update(task_tts, completed=100)
                self.console.print("✅ TTS Engine Ready (Kokoro + Windows SAPI fallback)")
                # Wait a moment for Kokoro to fully initialize before first speech
                await asyncio.sleep(0.5)
                await self.speak_async("Voice Assistant core sequence initiated.")
            except Exception as e:
                progress.update(task_tts, completed=100)
                self.console.print(f"[yellow]⚠️  TTS initialization issue: {e}[/yellow]")
            
            # 2. Whisper STT
            task_stt = progress.add_task("[cyan]Loading Whisper STT...", total=100)
            try:
                from faster_whisper import WhisperModel
                stt_profile = self.config.get("stt", {}).get("profile", "medium")
                stt_model = self.config.get("stt", {}).get("profiles", {}).get(stt_profile, "base.en")
                stt_device = self.config.get("stt", {}).get("device", "cuda")
                
                self.stt = await loop.run_in_executor(
                    None,
                    lambda: WhisperModel(stt_model, device=stt_device, compute_type="int8")
                )
                progress.update(task_stt, completed=100)
                self.console.print(f"✅ Whisper STT Ready ({stt_model})")
                await self.speak_async("Acoustic transcription module online.")
            except Exception as e:
                progress.update(task_stt, completed=100)
                self.console.print(f"[red]❌ Whisper STT failed: {e}[/red]")
            
            # 3. Audio Input Handler
            task_audio = progress.add_task("[cyan]Initializing Audio Input...", total=100)
            try:
                from .audio_utils import AudioRecorder
                self.audio = AudioRecorder()
                progress.update(task_audio, completed=100)
                self.console.print("✅ Audio Input Ready")
            except Exception as e:
                progress.update(task_audio, completed=100)
                self.console.print(f"[red]❌ Audio Input failed: {e}[/red]")
            
            # 4. Wake Word Engine
            task_wake = progress.add_task("[cyan]Loading Wake Word Engine...", total=100)
            try:
                from .wakeword import WakeWordListener
                wake_models = ["hey_jarvis"]  # Default model
                self.wake = WakeWordListener(model_names=wake_models, sensitivity=0.5)
                progress.update(task_wake, completed=100)
                self.console.print("✅ Wake Word Engine Ready")
            except Exception as e:
                progress.update(task_wake, completed=100)
                self.console.print(f"[yellow]⚠️  Wake Word Engine unavailable: {e}[/yellow]")
            
            # 5. Vision Handler (optional)
            task_vision = progress.add_task("[cyan]Initializing Vision Handler...", total=100)
            try:
                from .vision import VisionHandler
                self.vision = VisionHandler()
                progress.update(task_vision, completed=100)
                self.console.print("✅ Vision Handler Ready")
            except Exception as e:
                progress.update(task_vision, completed=100)
                self.console.print(f"[yellow]⚠️  Vision Handler unavailable: {e}[/yellow]")
            
            # 6. Ollama LLM
            task_llm = progress.add_task("[cyan]Connecting to Ollama...", total=100)
            try:
                llm_cfg = self.config.get("llm", {}).get("ollama", {})
                base_url = llm_cfg.get("base_url", "http://localhost:11434")
                active_profile = llm_cfg.get("active_profile", "fast")
                model_name = llm_cfg.get("profiles", {}).get(active_profile, "mistral:7b")
                system_prompt = self.config.get("prompts", {}).get("system_prompt", "")
                
                self.llm = OllamaClient(
                    base_url=base_url,
                    model=model_name,
                    system_prompt=system_prompt
                )
                
                # Test connection
                if await loop.run_in_executor(None, self.llm.test_connection):
                    progress.update(task_llm, completed=100)
                    self.console.print(f"✅ Ollama Connected ({model_name})")
                    await self.speak_async("Ollama processor link established.")
                else:
                    progress.update(task_llm, completed=100)
                    self.console.print("[red]❌ Ollama connection failed[/red]")
                    self.play_sound("error")
            except Exception as e:
                progress.update(task_llm, completed=100)
                self.console.print(f"[red]❌ Ollama initialization failed: {e}[/red]")
                self.play_sound("error")
        
        # Completion announcement
        self.console.print("\n[bold green]═══════════════════════════════════════════[/bold green]")
        self.console.print("[bold green]✅ System Ready - NVIDIA RTX Acceleration Active[/bold green]")
        self.console.print("[bold green]═══════════════════════════════════════════[/bold green]\n")
        
        await self.speak_async("System ready.")
        
        # Display controls
        self._display_controls()
        
        # Optional interactive configuration
        if await self._interactive_config():
            self.console.print("\n[bold cyan]⚙️  Configuration Menu[/bold cyan]\n")
            
            # Voice selection
            new_voice = self._show_voice_menu()
            if new_voice != self.config.get("tts", {}).get("voice", "af_heart"):
                self.console.print(f"\n[green]Voice changed to: {new_voice}[/green]")
                # Reinitialize TTS with new voice
                if self.tts:
                    try:
                        from .tts_service import TextToSpeechService
                        self.tts = TextToSpeechService(engine="auto", voice=new_voice)
                        await self.speak_async(f"Voice changed to {new_voice.replace('_', ' ')}")
                    except Exception as e:
                        self.console.print(f"[red]Could not change voice: {e}[/red]")
            
            self.console.print("")
    
    async def _consume_audio_and_process(self, mode: str):
        """Transcribe audio buffer and process based on mode"""
        logger.info(f"Processing audio for mode: {mode}")
        
        # Join frames and convert to audio
        audio_bytes = b"".join(self._frame_buffer)
        self._frame_buffer.clear()
        
        if not audio_bytes:
            logger.warning("No audio data to process")
            return
        
        try:
            # Convert raw PCM bytes to numpy float32 array
            audio_np = np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float32) / 32768.0
            
            # Transcribe
            logger.debug("Transcribing audio...")
            segments, info = self.stt.transcribe(audio_np, beam_size=5)
            transcript = " ".join([seg.text for seg in segments]).strip()
            
            logger.info(f"Transcription: {transcript}")
            
            if not transcript:
                logger.warning("Empty transcription")
                return
            
            # Handle different modes
            if mode == "dictation":
                logger.debug("Dictation mode: typing transcript")
                self._type_text(transcript + " ")
                return
            
            elif mode == "ai_typing":
                logger.debug("AI typing mode: getting LLM response")
                loop = asyncio.get_running_loop()
                response = await loop.run_in_executor(None, self.llm.chat, transcript)
                
                if response:
                    logger.debug(f"AI response: {response}")
                    self._type_text(response + " ")
                return
            
            elif mode == "screen_ai":
                logger.debug("Screen AI mode: capturing screenshot")
                screenshot_b64 = self._capture_screenshot_b64()
                
                if screenshot_b64:
                    # Process with vision
                    loop = asyncio.get_running_loop()
                    response = await loop.run_in_executor(
                        None,
                        self.llm.chat_with_image,
                        transcript,
                        screenshot_b64
                    )
                    
                    logger.info(f"Screen AI response: {response}")
                    self.console.print(f"\n[green]Assistant:[/green] {response}")
                    await self.speak_async(response)
                else:
                    # Fallback: just process the text
                    await self.process_interaction(transcript)
                return
            
            # Default: conversation mode
            logger.debug("Conversation mode: processing interaction")
            await self.process_interaction(transcript)
        
        except Exception as e:
            logger.error(f"Audio processing failed: {e}", exc_info=True)
            self.play_sound("error")
    
    async def process_interaction(self, user_input: str, image_data: Optional[str] = None):
        """Process user interaction with LLM"""
        if not user_input or not self.llm:
            return
        
        logger.info(f"User input: {user_input}")
        self.console.print(f"\n[bold blue]User:[/bold blue] {user_input}")
        self.console.print("[dim]Thinking...[/dim]")
        
        loop = asyncio.get_running_loop()
        
        try:
            if image_data:
                # Vision query
                response = await loop.run_in_executor(
                    None,
                    self.llm.chat_with_image,
                    user_input,
                    image_data
                )
                logger.info(f"LLM response (vision): {response}")
                self.console.print(f"[green]Assistant:[/green] {response}")
                await self.speak_async(response)
            else:
                # Regular chat - use streaming
                self.console.print("[green]Assistant:[/green] ", end="")
                full_response = ""
                
                # Stream response chunks
                for chunk in self.llm.chat_stream(user_input):
                    full_response += chunk
                    self.console.print(chunk, end="", highlight=False)
                
                self.console.print()  # New line
                logger.info(f"LLM response: {full_response}")
                
                # Speak the complete response
                if full_response:
                    await self.speak_async(full_response)
        
        except Exception as e:
            logger.error(f"Interaction error: {e}", exc_info=True)
            self.console.print(f"[red]Error: {e}[/red]")
            self.play_sound("error")
        
        finally:
            self.play_sound("stop")
    
    async def _run_hotkeys(self):
        """Run hotkey listener and process hotkey events"""
        if not PYNPUT_AVAILABLE:
            logger.error("pynput not available - cannot start hotkey mode")
            self.console.print("[red]Error: pynput not installed. Install with: pip install pynput[/red]")
            return
        
        logger.info("Starting hotkey mode")
        
        # Initialize audio recorder
        self._init_audio_recorder()
        
        if not self._audio_recorder:
            logger.error("Audio recorder failed to initialize")
            return
        
        # Start frame reader thread
        reader_thread = threading.Thread(target=self._frame_reader, daemon=True)
        reader_thread.start()
        logger.info("Audio frame reader started")
        
        # Create queue for hotkey events
        hotkey_queue = asyncio.Queue()
        
        # Hotkey state tracking
        ctrl_down = {"state": False}
        
        # Get hotkey bindings from config
        hotkeys = self.config.get("hotkeys", {})
        
        def on_press(key):
            """Handle key press events"""
            try:
                # Track Ctrl state
                if key in (keyboard.Key.ctrl_l, keyboard.Key.ctrl_r):
                    ctrl_down["state"] = True
                    return
                
                # Check if already recording
                if self._record_flag:
                    return
                
                # Map hotkeys to modes
                key_str = None
                if hasattr(key, 'name'):
                    key_str = key.name
                
                mode = None
                
                # Conversation (Ctrl+F2)
                if ctrl_down["state"] and key == keyboard.Key.f2:
                    mode = "conversation"
                # Dictation (Ctrl+F1)
                elif ctrl_down["state"] and key == keyboard.Key.f1:
                    mode = "dictation"
                # AI Typing (Ctrl+F3)
                elif ctrl_down["state"] and key == keyboard.Key.f3:
                    mode = "ai_typing"
                # Screen AI (Ctrl+F4)
                elif ctrl_down["state"] and key == keyboard.Key.f4:
                    mode = "screen_ai"
                # Reset conversation (Ctrl+F8)
                elif ctrl_down["state"] and key == keyboard.Key.f8:
                    try:
                        hotkey_queue.put_nowait(("reset", None))
                    except:
                        pass
                    return
                
                if mode:
                    logger.info(f"Hotkey activated: {mode}")
                    self._record_flag = True
                    self._mode_active = mode
                    self._frame_buffer.clear()
                    try:
                        hotkey_queue.put_nowait(("start", mode))
                    except:
                        pass
            
            except Exception as e:
                logger.error(f"Key press error: {e}")
        
        def on_release(key):
            """Handle key release events"""
            try:
                # Track Ctrl state
                if key in (keyboard.Key.ctrl_l, keyboard.Key.ctrl_r):
                    ctrl_down["state"] = False
                
                # Stop recording on key release
                if self._record_flag and key in (keyboard.Key.f1, keyboard.Key.f2, keyboard.Key.f3, keyboard.Key.f4):
                    self._record_flag = False
                    mode = self._mode_active
                    self._mode_active = None
                    
                    logger.info(f"Hotkey released: {mode}")
                    
                    try:
                        hotkey_queue.put_nowait(("process", mode))
                    except:
                        pass
                
                # Exit on Escape
                if key == keyboard.Key.esc:
                    logger.info("Escape pressed - exiting")
                    try:
                        hotkey_queue.put_nowait(("exit", None))
                    except:
                        pass
                    return False  # Stop listener
            
            except Exception as e:
                logger.error(f"Key release error: {e}")
        
        # Start keyboard listener
        listener = keyboard.Listener(on_press=on_press, on_release=on_release)
        listener.start()
        logger.info("Keyboard listener started")
        
        # Main event loop
        self.console.print("\n[bold green]⌨️  Hotkey mode active - ready for input![/bold green]\n")
        
        try:
            while True:
                try:
                    # Wait for events with timeout
                    event_type, event_data = await asyncio.wait_for(hotkey_queue.get(), timeout=1.0)
                    
                    if event_type == "exit":
                        logger.info("Exit event received")
                        break
                    
                    elif event_type == "start":
                        # Play start sound
                        self.play_sound("start")
                        self.console.print(f"[yellow]🎤 Recording ({event_data})...[/yellow]")
                    
                    elif event_type == "process":
                        # Play stop sound
                        self.play_sound("stop")
                        self.console.print("[dim]Processing...[/dim]")
                        
                        # Process the audio
                        await self._consume_audio_and_process(event_data)
                    
                    elif event_type == "reset":
                        # Reset conversation history
                        if self.llm:
                            self.llm.reset_conversation()
                            logger.info("Conversation reset")
                            self.console.print("\n[yellow]Conversation reset[/yellow]\n")
                            await self.speak_async("Conversation reset.")
                
                except asyncio.TimeoutError:
                    # Normal timeout - keep looping
                    continue
        
        except Exception as e:
            logger.error(f"Hotkey loop error: {e}", exc_info=True)
        
        finally:
            # Cleanup
            if self._audio_stream:
                self._audio_stream.stop_stream()
                self._audio_stream.close()
            if hasattr(self, '_pa'):
                self._pa.terminate()
            logger.info("Hotkey mode stopped")
    
    async def run(self):
        """Main pipeline execution"""
        logger.info("Starting pipeline")
        
        # Boot sequence
        await self.boot_sequence()
        
        # Main interaction loop
        mode = self.config.get("mode", "hotkey").lower()
        logger.info(f"Mode: {mode}")
        
        if mode == "hotkey":
            # Run hotkey mode
            await self._run_hotkeys()
        else:
            # TODO: Implement wake word mode
            self.console.print("\n[yellow]Wake word mode not yet implemented[/yellow]\n")
            self.console.print("Press Ctrl+C to exit\n")
            
            try:
                while True:
                    await asyncio.sleep(1)
            except KeyboardInterrupt:
                pass
        
        self.console.print("\n[yellow]Shutting down...[/yellow]")
        logger.info("Pipeline stopped")


async def main():
    """Entry point for pipeline"""
    pipeline = VoiceAssistantPipeline()
    await pipeline.run()


if __name__ == "__main__":
    asyncio.run(main())
