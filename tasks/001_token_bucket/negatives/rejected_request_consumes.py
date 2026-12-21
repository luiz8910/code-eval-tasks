# Known-bad: subtracts first and only checks afterwards, so a rejected request
# still drains the bucket; also trusts a backwards clock.
import time


class TokenBucket:
    def __init__(self, capacity, refill_rate, clock=time.monotonic):
        if capacity <= 0 or refill_rate < 0:
            raise ValueError
        self.capacity, self.rate, self.clock = capacity, refill_rate, clock
        self.tokens = float(capacity)
        self.last = clock()

    def available(self):
        now = self.clock()
        self.tokens = min(self.capacity, self.tokens + (now - self.last) * self.rate)
        self.last = now
        return self.tokens

    def allow(self, cost=1):
        if cost <= 0:
            raise ValueError
        if cost > self.capacity:
            return False
        self.tokens = self.available() - cost
        if self.tokens >= -1e-9:
            return True
        self.tokens = max(self.tokens, 0.0)
        return False
