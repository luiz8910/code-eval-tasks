# Bounded `gather`

A worker fans out HTTP calls to a partner API that allows at most N parallel requests.
Implement in `solution.py`:

```python
async def gather_limited(
    factories: Iterable[Callable[[], Awaitable[T]]],
    limit: int,
    *,
    return_exceptions: bool = False,
) -> list[T]: ...
```

Each factory is a zero-argument callable that returns an awaitable (for example
`lambda: fetch(url)`). Requirements:

1. Never have more than `limit` awaitables running at the same time. Call a factory
   only when a slot is free, so no coroutine object is created early.
2. Return results **in the same order as `factories`**, regardless of finishing order.
3. `return_exceptions=False`: as soon as any awaitable raises, cancel the ones still
   running, make sure they have finished cancelling, call **no** further factories, and
   raise that first exception.
4. `return_exceptions=True`: put the exception object in the result slot and continue.
5. An empty input returns `[]`. `limit < 1` raises `ValueError`.
6. Standard library only (`asyncio`). Do not use threads.
