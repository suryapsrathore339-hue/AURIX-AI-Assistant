"""Measure one-shot process startup + synthesis separately from playback.
Only synthetic phrases; no automatic sound and no persistent data.
"""
from statistics import median
from time import perf_counter
from aurix.tts.winrt import WinRTTTS
from aurix.core.exceptions import SpeechSynthesisError


def main():
    backend=WinRTTTS()
    for label,language,text in (
        ("English","en","Good evening, Mr. Rathore."),
        ("Hindi","hi","नमस्ते सर। बताइए, कैसे मदद करूँ?"),
        ("Hinglish","hinglish","Aap kaise hain, Sir?"),
    ):
        times=[]
        try:
            for _ in range(5):
                start=perf_counter()
                result=backend.synthesize(text,language)
                times.append((perf_counter()-start)*1000)
            print(f"{label}: voice={result.voice}; locale={result.locale}; audio={len(result.wav)} bytes; cold={times[0]:.2f} ms; median={median(times):.2f} ms; max={max(times):.2f} ms")
        except SpeechSynthesisError:
            print(f"{label}: WinRT synthesis unavailable; inspect local policy/voice availability")
    backend.close()

if __name__=="__main__":
    main()
