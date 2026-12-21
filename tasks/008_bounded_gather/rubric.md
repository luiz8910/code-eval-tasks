# Rubric: 008_bounded_gather

| Criterion | 0 | 1 | 2 |
|---|---|---|---|
| Concurrency bound | creates all coroutines up front, or semaphore around the wrong code | bound holds but coroutines created early | lazy factory calls, bound holds |
| Ordering | completion order | | input order |
| Fail-fast | other tasks keep running after the error | cancelled but not awaited | cancelled, awaited, no new factories started |
| Exception choice | raises a later or wrapped error | | the first error, as is |
| Clarity | nested callbacks, global state | | worker pool or semaphore with clear ownership |
