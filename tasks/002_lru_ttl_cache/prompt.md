# LRU cache with TTL

Implement an in-memory cache for a service that calls a slow upstream API. Put it in
`solution.py`.

```python
class LRUCache:
    def __init__(self, max_size: int, ttl: float | None = None, clock: Callable[[], float] = time.monotonic): ...
    def get(self, key, default=None): ...
    def set(self, key, value) -> None: ...
    def delete(self, key) -> bool: ...
    def __len__(self) -> int: ...
    def __contains__(self, key) -> bool: ...
```

Rules:

1. At most `max_size` live entries. When a **new** key is set and the cache is full, first
   drop expired entries; if it is still full, evict the **least recently used** entry.
2. `get` and `set` mark an entry as most recently used. `in` (`__contains__`) does **not**
   change recency.
3. With a `ttl`, an entry expires when `clock() - time_it_was_set >= ttl`. Expired entries
   behave as if absent everywhere (`get` returns `default`, `in` is `False`, `len` skips them).
4. `set` on an existing key replaces the value and restarts its TTL. `get` does not
   restart the TTL.
5. `delete` returns `True` if a live entry was removed, else `False`.
6. `ttl=None` means entries never expire.
7. Raise `ValueError` for `max_size <= 0` or `ttl <= 0`.

Operations should be O(1) on average, apart from purging expired entries.
