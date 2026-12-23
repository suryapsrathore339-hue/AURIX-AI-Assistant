"""Local synthetic A/B evaluation; never sends microphone or personal data."""
import argparse
import sys
from statistics import median
from time import perf_counter, perf_counter_ns
from unittest.mock import patch

from aurix.tts.language import detect_language, prepare_local_speech
from scripts._day21_legacy_language import normalize_hinglish as legacy_normalize

CASES = (
    ("Mujhe samjhna hai ye algorithm.", "hinglish"),
    ("Mujhe samajh nahi aa raha ye algorithm.", "hinglish"),
    ("Yaar, aaj mera target complete nahi hua.", "hinglish"),
    ("Sir, aapka CPU usage 25% hai. RAM aur GPU performance dekhte hain.", "hinglish"),
    ("मुझे algorithm समझना है।", "hi"),
    ("Good evening, Mr. Rathore. AURIX is ready.", "en"),
)

def legacy(text, language):
    return legacy_normalize(text) if language in ("hinglish", "hi-en") else text

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true", help="Synthesize original and refined text via local WinRT")
    parser.add_argument("--listen", action="store_true", help="Also play both WAVs; compare by ear")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    for text, lang in CASES:
        print("\nOriginal:", text)
        print("Detected:", detect_language(text), "| requested:", lang)
        print("A (original):", legacy(text, lang))
        print("B (refined): ", prepare_local_speech(text, lang))
    samples = []
    for i in range(10000):
        text, lang = CASES[i % len(CASES)]
        start = perf_counter_ns()
        prepare_local_speech(text, lang)
        samples.append((perf_counter_ns()-start)/1e6)
    samples.sort()
    print(f"Normalization: median={median(samples):.4f} ms P95={samples[9499]:.4f} ms max={samples[-1]:.4f} ms")
    if not (args.live or args.listen):
        return
    from aurix.tts.winrt import WinRTTTS, _play
    backend = WinRTTTS(persistent=True)
    try:
        for i, (text, lang) in enumerate(CASES,1):
            print(f"\nCase {i}: {text}")
            for name, fn in (("A", legacy), ("B", prepare_local_speech)):
                start = perf_counter()
                with patch("aurix.tts.winrt.prepare_local_speech", fn):
                    audio = backend.synthesize(text, lang)
                print(f"{name}: voice={audio.voice}; locale={audio.locale}; "
                      f"synthesis={(perf_counter()-start)*1000:.2f} ms; bytes={len(audio.wav)}", flush=True)
                if args.listen:
                    _play(audio.wav)
        print("Review pronunciation, pauses, intelligibility, consistency and perceived naturalness. No claim of neural voice quality.")
    finally:
        backend.close()
        print("Worker closed.")

if __name__ == "__main__":
    main()
