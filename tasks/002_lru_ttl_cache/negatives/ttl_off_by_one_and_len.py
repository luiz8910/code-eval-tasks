# Known-bad: expires with `>` instead of `>=`, and len() counts expired entries.
import time
from collections import OrderedDict


class LRUCache:
    def __init__(self, max_size, ttl=None, clock=time.monotonic):
        if max_size <= 0 or (ttl is not None and ttl <= 0):
            raise ValueError
        self.max, self.ttl, self.clock = max_size, ttl, clock
        self.data = OrderedDict()

    def _alive(self, key):
        if key not in self.data:
            return False
        _, at = self.data[key]
        return self.ttl is None or self.clock() - at <= self.ttl

    def get(self, key, default=None):
        if not self._alive(key):
            return default
        self.data.move_to_end(key)
        return self.data[key][0]

    def set(self, key, value):
        if key not in self.data and len(self.data) >= self.max:
            self.data.popitem(last=False)
        self.data[key] = (value, self.clock())
        self.data.move_to_end(key)

    def delete(self, key):
        return self.data.pop(key, None) is not None

    def __contains__(self, key):
        return self._alive(key)

    def __len__(self):
        return len(self.data)
