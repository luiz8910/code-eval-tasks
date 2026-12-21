# Rubric: 001_token_bucket

Hidden tests decide correctness. Reviewers score the following on a 0-2 scale.

| Criterion | 0 | 1 | 2 |
|---|---|---|---|
| Correctness of refill math | refill ignores elapsed time or the cap | correct but drifts, e.g. no tolerance | continuous, capped, tolerant |
| Failure semantics | a rejected request consumes tokens | | rejected requests leave state untouched |
| Clock handling | reads `time` directly, ignores injected clock | uses clock, breaks on backwards time | injected clock, monotonic-safe |
| Validation | none | partial | all three `ValueError` cases |
| Readability | | | small private `_refill()` helper, no duplicated math |

Common mistakes seen in model answers: deducting tokens before checking, forgetting the cap,
raising on `cost > capacity`, adding negative elapsed time.
