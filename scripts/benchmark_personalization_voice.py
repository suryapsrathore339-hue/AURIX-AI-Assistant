"""Measure speech dispatch only, with synthetic no-I/O backend counters."""
from statistics import median
from time import perf_counter_ns

from aurix.handlers.memory import MemoryResponse
from aurix.handlers.response_types import LocalSpeechResponse
from aurix.tts.manager import TTSManager


class CounterBackend:
    def __init__(self):
        self.calls = 0

    def speak(self,text,language):
        self.calls += 1
        return "synthetic result"


def main():
    online,offline=CounterBackend(),CounterBackend()
    manager=TTSManager(online=online,offline=offline,enabled=True,online_enabled=True)
    scenarios=(("Legacy sensitive", "Hello", True, True),
               ("Personalized offline", LocalSpeechResponse("Namaste, Sir."), False, True),
               ("Private blocked", MemoryResponse("Synthetic profile"), False, False))
    for label,message,sensitive,should_speak in scenarios:
        samples=[]
        for _ in range(20):
            manager.speak(message,sensitive=sensitive)
        online.calls=offline.calls=0
        for _ in range(10000):
            start=perf_counter_ns()
            manager.speak(message,sensitive=sensitive)
            samples.append((perf_counter_ns()-start)/1e6)
        assert online.calls==0
        assert offline.calls==(10000 if should_speak else 0)
        samples.sort()
        print(f"{label}: median={median(samples):.6f} ms P95={samples[9499]:.6f} ms "
              f"max={max(samples):.6f} ms offline={offline.calls} online={online.calls} PASS")
    print("Dispatch only; no actual playback, personal database or network I/O.")


if __name__=="__main__":
    main()
