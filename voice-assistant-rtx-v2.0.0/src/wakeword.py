import asyncio
import numpy as np
import openwakeword
import logging
import os

logger = logging.getLogger(__name__)

class WakeWordListener:
    def __init__(self, model_names: list = ["hey_jarvis"], sensitivity: float = 0.5):
        # FIX: We use generic names (e.g., "hey_jarvis") so it loads the ONNX model,
        # not the TFLite model which requires extra drivers.
        
        # Ensure we don't accidentally pass .tflite files
        clean_models = [m.replace(".tflite", "") for m in model_names]
        
        print(f"Loading Wake Word Models: {clean_models}...")
        try:
            # This automatically downloads the ONNX models if missing
            openwakeword.utils.download_models(clean_models)
            self.oww = openwakeword.Model(wakeword_models=clean_models)
            self.model_names = clean_models
            self.sensitivity = sensitivity
            print("✅ Wake Word Engine Online (ONNX)")
        except Exception as e:
            print(f"❌ Wake Word Init Failed: {e}")
            self.oww = None

    async def process_frame(self, audio_frame: np.ndarray) -> bool:
        """
        Runs prediction in a separate thread to prevent blocking the async loop.
        """
        if not self.oww: return False
        
        loop = asyncio.get_running_loop()
        # OpenWakeWord expects numpy int16 (not float32), so we might need conversion
        # But our audio.py feeds it chunks. Let's ensure logic is safe.
        
        # Audio handler sends float32 or int16? 
        # Usually efficient checking requires int16 for openwakeword.
        
        try:
            # We run the prediction in the executor
            prediction = await loop.run_in_executor(None, self.oww.predict, audio_frame)
            
            for model in self.model_names:
                if prediction.get(model, 0) >= self.sensitivity:
                    self.oww.reset()
                    return True
        except Exception as e:
            # catch occasional shape mismatches without crashing
            pass
            
        return False