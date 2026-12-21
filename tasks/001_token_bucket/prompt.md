# Token bucket rate limiter

You are adding rate limiting to an HTTP API. Implement a token bucket in `solution.py`.

```python
class TokenBucket:
    def __init__(self, capacity: int, refill_rate: float, clock: Callable[[], float] = time.monotonic): ...
    def allow(self, cost: int = 1) -> bool: ...
    def available(self) -> float: ...
```

Requirements:

1. The bucket starts **full** (`capacity` tokens).
2. Tokens refill **continuously** at `refill_rate` tokens per second, measured with `clock()`,
   and never exceed `capacity`.
3. `allow(cost)` returns `True` and removes `cost` tokens if at least `cost` tokens are
   available. Otherwise it returns `False` and removes **nothing**.
4. A request with `cost > capacity` can never succeed: return `False`, do not raise.
5. `available()` returns the current number of tokens (after refilling).
6. If the clock goes backwards, add no tokens and keep the latest time seen.
7. Raise `ValueError` if `capacity <= 0`, `refill_rate < 0` or `cost <= 0`.
   `refill_rate == 0` is valid (the bucket never refills).
8. Compare token counts with a tolerance of `1e-9` so that `0.1`-sized refills add up.

Use only the standard library.
