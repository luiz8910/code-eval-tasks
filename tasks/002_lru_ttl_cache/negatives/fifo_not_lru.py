# Known-bad: evicts in insertion order (FIFO); get never refreshes recency.
import time


class LRUCache:
    def __init__(self, max_size, ttl=None, clock=time.monotonic):
        if max_size <= 0 or (ttl is not None and ttl <= 0):
            raise ValueError
        self.max, self.ttl, self.clock = max_size, ttl, clock
        self.data = {}

    def _alive(self, key):
        if key not in self.data:
            return False
        _, at = self.data[key]
        if self.ttl is not None and self.clock() - at >= self.ttl:
            del self.data[key]
            return False
        return True

    def get(self, key, default=None):
        return self.data[key][0] if self._alive(key) else default

    def set(self, key, value):
        if not self._alive(key) and len(self.data) >= self.max:
            del self.data[next(iter(self.data))]
        self.data.pop(key, None)
        self.data[key] = (value, self.clock())

    def delete(self, key):
        if self._alive(key):
            del self.data[key]
            return True
        return False

    def __contains__(self, key):
        return self._alive(key)

    def __len__(self):
        return sum(self._alive(k) for k in list(self.data))
