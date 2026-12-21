# Rubric: 004_retry_backoff

| Criterion | 0 | 1 | 2 |
|---|---|---|---|
| Delay schedule | wrong exponent or no cap | | exact `min(max, base * 2**i)` |
| Sleep count | sleeps after the final failure | | exactly `attempts - 1` sleeps |
| Exception filtering | retries everything, incl. `BaseException` | | only `retry_on`; others propagate untouched |
| Re-raise | wraps or loses traceback | | re-raises the original last exception |
| Testability | calls `time.sleep` directly | | uses injected `sleep` and `jitter` |
