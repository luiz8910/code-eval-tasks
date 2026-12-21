# Known-bad: forgets to cap refilled tokens at capacity.
import time


class TokenBucket:
    def __init__(self, capacity, refill_rate, clock=time.monotonic):
        if capacity <= 0 or refill_rate < 0:
            raise ValueError
        self.capacity, self.rate, self.clock = capacity, refill_rate, clock
        self.tokens = float(capacity)
        self.last = clock()

    def _refill(self):
        now = self.clock()
        if now > self.last:
            self.tokens += (now - self.last) * self.rate
            self.last = now

    def available(self):
        self._refill()
        return self.tokens

    def allow(self, cost=1):
        if cost <= 0:
            raise ValueError
        if cost > self.capacity:
            return False
        self._refill()
        if self.tokens + 1e-9 >= cost:
            self.tokens -= cost
            return True
        return False
