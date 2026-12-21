# Evaluation report: sample submissions (one per result type)

**Solved 4/10 tasks** (strict pass@1: every hidden test must pass). Mean per-task test score: 68%.

| Difficulty | Solved |
|---|---|
| easy | 1/2 |
| medium | 3/6 |
| hard | 0/2 |

| Task | Difficulty | Result | Tests passed |
|---|---|---|---|
| `001_token_bucket` | medium | PASS | 16/16 |
| `002_lru_ttl_cache` | medium | FAIL | 18/19 |
| `003_http_range_header` | medium | PASS | 40/40 |
| `004_retry_backoff` | easy | PASS | 11/11 |
| `005_invoice_totals` | easy | FAIL | 23/26 |
| `006_semver_sort` | medium | PASS | 30/30 |
| `007_dependency_order` | medium | TIMEOUT | 0/0 |
| `008_bounded_gather` | hard | ERROR | 0/1 |
| `009_json_patch` | hard | FAIL | 42/45 |
| `010_access_log_stats` | medium | MISSING | 0/0 |

## What went wrong

### `002_lru_ttl_cache`: FAIL
- `test_contains_does_not_refresh_recency`: AssertionError: assert 'a' not in <solution.LRUCache object at 0x7fe853ce0510>

### `005_invoice_totals`: FAIL
- `test_line_rounding_is_half_up_not_bankers`: AssertionError: assert '0.12' == '0.13'
- `test_no_float_drift`: AssertionError: assert '1.00' == '1.01'
- `test_tax_half_up`: AssertionError: assert '0.12' == '0.13'

### `007_dependency_order`: TIMEOUT
- exceeded 10s

### `008_bounded_gather`: ERROR
- ImportError: cannot import name 'gather_limited' from 'solution' (<sandbox>/solution.py)

### `009_json_patch`: FAIL
- `test_test_operation_json_equality[True-1-False]`: Failed: DID NOT RAISE PatchError
- `test_test_operation_json_equality[0-False-False]`: Failed: DID NOT RAISE PatchError
- `test_test_operation_json_equality[actual5-expected5-False]`: Failed: DID NOT RAISE PatchError

### `010_access_log_stats`: MISSING
- no file at examples/sample_run/submissions/010_access_log_stats/solution.py
