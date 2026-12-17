from time import monotonic
from threading import RLock
import math

class HardwareCache:
    def __init__(self, ttl=300, clock=monotonic):
        if type(ttl) not in (int,float) or not math.isfinite(ttl) or ttl <= 0:
            raise ValueError('Invalid TTL')
        self.ttl, self.clock = ttl, clock
        self.entries = {}
        self.lock = RLock()

    def get(self, key):
        with self.lock:
            entry = self.entries.get(key)
            if entry is not None and self.clock() < entry[0]:
                return entry[1]
            self.entries.pop(key, None)
            return None

    def put(self, key, value):
        with self.lock:
            self.entries[key] = (self.clock()+self.ttl, value)

    def clear(self):
        with self.lock:
            self.entries.clear()
