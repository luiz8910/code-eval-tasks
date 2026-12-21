import time
from collections import OrderedDict

_MISS = object()


class LRUCache:
    def __init__(self, max_size, ttl=None, clock=time.monotonic):
        if max_size <= 0:
            raise ValueError("max_size must be positive")
        if ttl is not None and ttl <= 0:
            raise ValueError("ttl must be positive")
        self.max_size, self.ttl, self.clock = max_size, ttl, clock
        self._items = OrderedDict()

    def _is_expired(self, stored_at):
        return self.ttl is not None and self.clock() - stored_at >= self.ttl

    def get(self, key, default=None):
        item = self._items.get(key, _MISS)
        if item is _MISS:
            return default
        value, stored_at = item
        if self._is_expired(stored_at):
            del self._items[key]
            return default
        self._items.move_to_end(key)
        return value

    def set(self, key, value):
        if key not in self._items and len(self._items) >= self.max_size:
            for k in [k for k, (_, at) in self._items.items() if self._is_expired(at)]:
                del self._items[k]
            if len(self._items) >= self.max_size:
                self._items.popitem(last=False)
        self._items[key] = (value, self.clock())
        self._items.move_to_end(key)

    def delete(self, key):
        present = key in self
        self._items.pop(key, None)
        return present

    def __contains__(self, key):
        # Reuses get() so expiry is handled in one place.
        return self.get(key, _MISS) is not _MISS

    def __len__(self):
        return sum(1 for _, at in self._items.values() if not self._is_expired(at))
