import time


class TokenBucket:
    """Classic token bucket; refill is computed lazily on each call."""

    def __init__(self, capacity, refill_rate, clock=time.monotonic):
        if capacity <= 0:
            raise ValueError("capacity must be > 0")
        if refill_rate < 0:
            raise ValueError("refill_rate must be >= 0")
        self.capacity = capacity
        self.refill_rate = refill_rate
        self.clock = clock
        self.tokens = float(capacity)
        self.updated_at = clock()

    def available(self):
        now = self.clock()
        elapsed = max(0.0, now - self.updated_at)
        self.tokens = min(self.capacity, self.tokens + elapsed * self.refill_rate)
        self.updated_at = max(self.updated_at, now)
        return self.tokens

    def allow(self, cost=1):
        if cost <= 0:
            raise ValueError("cost must be > 0")
        if cost > self.capacity or self.available() < cost - 1e-9:
            return False
        self.tokens = max(0.0, self.tokens - cost)
        return True
