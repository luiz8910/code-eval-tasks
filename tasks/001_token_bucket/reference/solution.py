import time
from typing import Callable

_EPS = 1e-9


class TokenBucket:
    def __init__(self, capacity: int, refill_rate: float, clock: Callable[[], float] = time.monotonic):
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        if refill_rate < 0:
            raise ValueError("refill_rate must not be negative")
        self._capacity = float(capacity)
        self._rate = float(refill_rate)
        self._clock = clock
        self._tokens = float(capacity)
        self._last = clock()

    def _refill(self) -> None:
        now = self._clock()
        if now > self._last:
            self._tokens = min(self._capacity, self._tokens + (now - self._last) * self._rate)
            self._last = now

    def available(self) -> float:
        self._refill()
        return self._tokens

    def allow(self, cost: int = 1) -> bool:
        if cost <= 0:
            raise ValueError("cost must be positive")
        if cost > self._capacity:
            return False
        self._refill()
        if self._tokens + _EPS >= cost:
            self._tokens = max(0.0, self._tokens - cost)
            return True
        return False
