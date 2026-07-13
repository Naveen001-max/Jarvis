import os
import onnxruntime as ort
import numpy as np
import sounddevice as sd
import json

VOICE_DIR = "voices"
VOICE_MODEL = os.path.join(VOICE_DIR, "hi_IN-pratham-medium.onnx")
VOICE_CONFIG = os.path.join(VOICE_DIR, "hi_IN-pratham-medium.onnx.json")

class JarvisTTS:
    def __init__(self):
        try:
            self.sess = ort.InferenceSession(VOICE_MODEL)
            with open(VOICE_CONFIG, "r", encoding="utf-8") as f:
                self.cfg = json.load(f)
            self.ok = True
            print("[TTS] Hindi voice loaded (offline ONNX)")
        except Exception as e:
            print("[TTS] ❌ Failed to load:", e)
            self.ok = False

    def speak(self, text):
        if not self.ok:
            print("[TTS] ❌ Offline TTS not loaded.")
            return

        # Convert text → phonemes
        # Using naive char embedding (model-specific)
        tokens = np.array([[ord(c) for c in text]], dtype=np.int64)

        # Run ONNX inference
        audio = self.sess.run(None, {"input_text": tokens})[0].flatten()

        # Normalize audio
        audio = audio / np.max(np.abs(audio))

        # Play
        sd.play(audio, 22050)
        sd.wait()

tts = JarvisTTS()
