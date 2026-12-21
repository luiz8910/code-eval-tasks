# Sample run

`submissions/` holds one answer per task, written by hand to exercise every result the
evaluator can report and to reproduce bugs that show up in model answers:

| Task | What the answer does | Result |
|---|---|---|
| 001, 003, 004, 006 | correct, written independently of the reference | pass |
| 002 | `__contains__` calls `get()`, so `in` changes LRU order | fail |
| 005 | `quantize()` without `ROUND_HALF_UP` (banker's rounding) | fail |
| 007 | loops forever when the graph has a cycle | timeout |
| 008 | correct idea, but names the function `bounded_gather` | error |
| 009 | reference with Python `==` in the `test` op, so `True == 1` | fail |
| 010 | no answer | missing |

Regenerate the report with:

```bash
python -m evaluator run --submissions examples/sample_run/submissions \
    --out examples/sample_run --label "sample submissions (one per result type)"
```

To grade a real model, run `python -m evaluator prompt --task <id>`, give the output to the
model, save its code block as `<dir>/<id>/solution.py`, then run the command above with
`--submissions <dir>`.
