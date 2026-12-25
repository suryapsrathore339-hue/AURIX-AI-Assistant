import io
import wave
import struct
from aurix.desktop.avatar_audio import mouth_envelope


def test_silence_and_loud_audio():
    out = io.BytesIO()
    with wave.open(out, 'wb') as wav:
        wav.setparams((1, 2, 8000, 0, 'NONE', 'not compressed'))
        wav.writeframes(struct.pack('<800h', *([0]*400+[16000]*400)))
    assert mouth_envelope(out.getvalue()) == [0.0, 1.0]
