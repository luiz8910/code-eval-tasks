# code-eval-tasks

A small, hand-built benchmark of **backend coding tasks for evaluating LLM-written code**,
plus the harness that grades model answers against hidden tests.

Each task is written the way coding tasks for model training and evaluation are usually
written: a clear prompt, a reference solution, hidden tests that go after edge cases, a
quality rubric for human or LLM-judge review, a difficulty label, and **known-bad
solutions** that prove the tests actually catch the mistakes models tend to make.

This is a personal project. The tasks come from problems I deal with as a backend
developer (rate limiting, caching, HTTP semantics, money, async fan-out, log analysis).

## Tasks

| ID | Task | Difficulty | Hidden tests | Known-bad solutions |
|---|---|---|---|---|
| `001_token_bucket` | Token bucket rate limiter with an injectable clock | medium | 16 | 2 |
| `002_lru_ttl_cache` | LRU cache with per-entry TTL | medium | 19 | 2 |
| `003_http_range_header` | Parse an HTTP `Range` header (RFC 9110) | medium | 40 | 2 |
| `004_retry_backoff` | Retry with capped exponential backoff | easy | 11 | 2 |
| `005_invoice_totals` | Invoice totals with exact decimal rounding | easy | 26 | 2 |
| `006_semver_sort` | SemVer 2.0.0 precedence and sorting | medium | 30 | 2 |
| `007_dependency_order` | Deterministic build order with cycle reporting | medium | 14 | 2 |
| `008_bounded_gather` | `asyncio` gather with a concurrency limit and fail-fast cancellation | hard | 13 | 2 |
| `009_json_patch` | JSON Patch (RFC 6902) without mutating the input | hard | 45 | 2 |
| `010_access_log_stats` | Per-endpoint p95 latency and error rate from access logs | medium | 33 | 2 |

## Task format

```
tasks/<id>/
  task.toml              id, title, difficulty, tags, skills, timeout
  prompt.md              the only thing the model sees
  reference/solution.py  a correct solution
  tests/test_*.py        hidden tests, run against the model's solution.py
  negatives/*.py         plausible wrong answers that the tests must reject
  rubric.md              0-2 scoring guide for code quality beyond pass/fail
```

Design rules for every task are in [docs/authoring-guide.md](docs/authoring-guide.md).
In short: the prompt states every behaviour the tests check, tests are deterministic
(time and sleep are injected, no network, no wall clock), and each task ships with at least
two known-bad solutions built from real failure modes such as banker's rounding on money,
`str.isdigit()` accepting `"²"`, `True == 1` in JSON comparisons, and results returned in
completion order instead of input order.

## Quick start

Python 3.11+ and pytest.

```bash
pip install -r requirements.txt

python -m evaluator list                       # list tasks
python -m evaluator prompt --task 009_json_patch   # what a model is shown
python -m evaluator validate                   # check the benchmark itself
python -m evaluator run --submissions examples/sample_run/submissions \
    --out examples/sample_run --label "sample"  # grade a set of answers
python -m pytest                               # tests for the harness
```

### `validate`

Checks the benchmark, not a model: every reference solution must pass all hidden tests,
and every known-bad solution must fail at least one.

```
[ok] 005_invoice_totals: reference 26/26
        [caught] negatives/bankers_rounding_tax_per_line.py: 22/26 passed; caught by test_line_rounding_is_half_up_not_bankers, ...
        [caught] negatives/float_math.py: 23/26 passed; caught by test_line_rounding_is_half_up_not_bankers, test_no_float_drift, ...
...
Benchmark is valid.
```

### `run`

Grades one answer per task. Put each answer at `<dir>/<task_id>/solution.py`. Every
solution runs in a fresh temporary folder with a copy of the hidden tests, a minimal
environment and the task's timeout. A task counts as solved only if **all** hidden tests
pass (strict pass@1); the partial test score is reported as well.

Results are `pass`, `fail`, `error` (syntax or import error, wrong function name),
`timeout` (for example an infinite loop on a cyclic graph) or `missing`.
Output: `results.json` for scripts and `report.md` for people.

[examples/sample_run/report.md](examples/sample_run/report.md) shows a full report. Its
submissions are hand-written to cover every result type and the most common bugs; see
[examples/sample_run/README.md](examples/sample_run/README.md).

## Grading beyond tests

Hidden tests decide correctness. Each `rubric.md` adds a 0-2 scale for things tests
cannot fully judge: design, complexity, readability and whether the code follows the
spirit of the prompt (for example, using the injected clock instead of `time.time()`).
The rubrics also list the mistakes the known-bad solutions are modelled on.

## Limitations

- The harness isolates each run in a temporary folder and subprocess with a timeout. It
  is **not** a security sandbox; run untrusted code inside a container or VM.
- Ten tasks is a small set. It is meant to show the method, not to rank models.

## License

MIT
