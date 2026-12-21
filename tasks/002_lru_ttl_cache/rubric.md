# Rubric: 002_lru_ttl_cache

| Criterion | 0 | 1 | 2 |
|---|---|---|---|
| Eviction order | FIFO or random | LRU but `in` changes recency | true LRU, `in` is read-only |
| TTL semantics | `>` instead of `>=`, or `get` extends TTL | | exact boundary, `set` restarts TTL |
| Expired vs live eviction | live entry evicted while expired ones remain | | expired purged first |
| Complexity | O(n) list scans per call | | `OrderedDict` / dict + linked list |
| API hygiene | `len` counts expired entries | | consistent "expired means absent" |
