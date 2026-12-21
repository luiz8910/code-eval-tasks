# Retry with exponential backoff

Calls to a payment provider fail now and then. Write a helper in `solution.py`:

```python
def retry(
    fn: Callable[[], T],
    *,
    attempts: int = 3,
    base_delay: float = 0.1,
    max_delay: float = 2.0,
    retry_on: tuple[type[BaseException], ...] = (Exception,),
    sleep: Callable[[float], None] = time.sleep,
    jitter: Callable[[float], float] | None = None,
) -> T: ...
```

1. Call `fn()` up to `attempts` times and return its first successful result.
2. Retry only when the raised exception is an instance of a type in `retry_on`. Any other
   exception propagates at once, without sleeping.
3. Before retry number `i` (0-based: the first retry is `i = 0`), sleep for
   `min(max_delay, base_delay * 2 ** i)`. If `jitter` is given, sleep for
   `jitter(that_delay)` instead.
4. Never sleep after the last attempt.
5. When all attempts fail, re-raise the **last** exception object itself (not a wrapper).
6. Raise `ValueError` if `attempts < 1`, before calling `fn`.
