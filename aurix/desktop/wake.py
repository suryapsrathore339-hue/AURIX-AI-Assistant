"""Opt-in wake monitoring, owned by the backend thread."""
import os
from pathlib import Path

class WakeMonitor:
    def __init__(self):
        from aurix.config import config
        from aurix.audio.devices import AudioDeviceManager
        from aurix.audio.stream import AudioStream
        from aurix.wakeword.detector import WakeWordDetector
        manager = AudioDeviceManager()
        name = os.getenv('AURIX_DESKTOP_MICROPHONE', '')
        matches = [d for d in manager.list_input_devices() if d.name == name] if name else [manager.get_default_input_device()]
        if len(matches) != 1 or not Path(config.wake_model).is_file():
            raise RuntimeError('Wake model or microphone unavailable')
        self.detector = WakeWordDetector()
        self.detector.load_model()
        self.stream = AudioStream(device_index=matches[0].index)

    def start(self):
        self.detector.reset()
        self.stream.start()

    def poll(self):
        chunk = self.stream.read(timeout=0)
        return chunk is not None and self.detector.predict(chunk).detected

    def stop(self):
        self.stream.stop()
