"""Compute a lightweight mouth-motion envelope from local PCM audio."""
import io
import wave
import math


def mouth_envelope(data):
    with wave.open(io.BytesIO(data), 'rb') as wav:
        width, channels, rate = wav.getsampwidth(), wav.getnchannels(), wav.getframerate()
        frames = max(1, rate // 20)
        values = []
        while chunk := wav.readframes(frames):
            samples = [((chunk[i] - 128) if width == 1 else int.from_bytes(chunk[i:i+width], 'little', signed=True)) / (2 ** (width*8-1)) for i in range(0, len(chunk), width)]
            values.append(math.sqrt(sum(s*s for s in samples) / len(samples)))
    peak = max(values, default=0)
    return [min(1.0, v / max(peak * .55, .015)) for v in values]
