import time
from collections import OrderedDict
from typing import Any, Callable

_MISSING = object()


class LRUCache:
    def __init__(self, max_size: int, ttl: float | None = None, clock: Callable[[], float] = time.monotonic):
        if max_size <= 0:
            raise ValueError("max_size must be positive")
        if ttl is not None and ttl <= 0:
            raise ValueError("ttl must be positive")
        self._max = max_size
        self._ttl = ttl
        self._clock = clock
        self._data: "OrderedDict[Any, tuple[Any, float]]" = OrderedDict()

    def _expired(self, stored_at: float, now: float) -> bool:
        return self._ttl is not None and now - stored_at >= self._ttl

    def _live(self, key) -> Any:
        item = self._data.get(key, _MISSING)
        if item is _MISSING:
            return _MISSING
        value, stored_at = item
        if self._expired(stored_at, self._clock()):
            del self._data[key]
            return _MISSING
        return value

    def _purge_expired(self) -> None:
        if self._ttl is None:
            return
        now = self._clock()
        for key in [k for k, (_, at) in self._data.items() if self._expired(at, now)]:
            del self._data[key]

    def get(self, key, default=None):
        value = self._live(key)
        if value is _MISSING:
            return default
        self._data.move_to_end(key)
        return value

    def set(self, key, value) -> None:
        now = self._clock()
        if self._live(key) is _MISSING and len(self._data) >= self._max:
            self._purge_expired()
            while len(self._data) >= self._max:
                self._data.popitem(last=False)
        self._data[key] = (value, now)
        self._data.move_to_end(key)

    def delete(self, key) -> bool:
        if self._live(key) is _MISSING:
            return False
        del self._data[key]
        return True

    def __contains__(self, key) -> bool:
        return self._live(key) is not _MISSING

    def __len__(self) -> int:
        self._purge_expired()
        return len(self._data)
