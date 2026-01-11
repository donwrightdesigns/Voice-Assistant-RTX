import base64
import io
import asyncio
import logging
from PIL import Image

# Try imports, handle errors if dependencies missing
try:
    import pyautogui
    from pynput import keyboard
except ImportError:
    print("Warning: 'pyautogui' or 'pynput' not found. Screen features disabled.")
    pyautogui = None

logger = logging.getLogger(__name__)

class VisionHandler:
    def __init__(self):
        self.enabled = pyautogui is not None
        self.loop = None

    async def start_hotkey_listener(self, callback_coroutine):
        """
        Starts a background listener for F14.
        """
        if not self.enabled: return

        self.loop = asyncio.get_running_loop()

        def on_release(key):
            try:
                # Check for F14 (Virtual Key mapping varies, usually safe to check name)
                if hasattr(key, 'name') and key.name == 'f14':
                    # We must schedule the async callback from this thread
                    asyncio.run_coroutine_threadsafe(callback_coroutine(), self.loop)
                
                # Alternative: Manual Trigger if F14 unavailable
                elif key == keyboard.Key.f14: 
                    asyncio.run_coroutine_threadsafe(callback_coroutine(), self.loop)
            except Exception as e:
                logger.error(f"Hotkey Error: {e}")

        # Non-blocking listener
        listener = keyboard.Listener(on_release=on_release)
        listener.start()

    async def capture_screen(self) -> str:
        """
        Captures screen and returns Base64 string optimized for LLMs.
        """
        if not self.enabled: return None

        # Run screenshot in executor to prevent blocking
        loop = asyncio.get_running_loop()
        img_base64 = await loop.run_in_executor(None, self._take_screenshot)
        return img_base64

    def _take_screenshot(self):
        """Sync function to be run in thread"""
        screenshot = pyautogui.screenshot()
        
        # Resize for performance (RTX 4090 doesn't need 4k input for basic reading)
        screenshot.thumbnail((1024, 1024)) 
        
        buffered = io.BytesIO()
        screenshot.save(buffered, format="JPEG", quality=80)
        return base64.b64encode(buffered.getvalue()).decode("utf-8")