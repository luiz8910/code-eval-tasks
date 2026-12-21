"""Tests for the evaluator itself (run with `pytest` from the repo root)."""

import json
import shutil
from pathlib import Path

from evaluator.cli import main
from evaluator.runner import ERROR, FAIL, MISSING, PASS, TIMEOUT, run_solution
from evaluator.tasks import load_task, load_tasks

ROOT = Path(__file__).resolve().parent.parent


def test_all_tasks_load_with_metadata():
    tasks = load_tasks()
    assert len(tasks) >= 10
    for t in tasks:
        assert t.difficulty in ("easy", "medium", "hard")
        assert t.negatives, f"{t.id} needs at least one known-bad solution"


def test_reference_passes_and_negative_fails():
    task = load_task(ROOT / "tasks" / "004_retry_backoff")
    assert run_solution(task, task.reference).status == PASS
    assert all(run_solution(task, n).status == FAIL for n in task.negatives)


def test_missing_and_import_errors(tmp_path):
    task = load_task(ROOT / "tasks" / "004_retry_backoff")
    assert run_solution(task, tmp_path / "nope.py").status == MISSING
    broken = tmp_path / "solution.py"
    broken.write_text("def retry(:\n")
    res = run_solution(task, broken)
    assert res.status == ERROR and "SyntaxError" in res.detail


def test_timeout(tmp_path):
    task = load_task(ROOT / "tasks" / "004_retry_backoff")
    slow = tmp_path / "solution.py"
    slow.write_text("while True:\n    pass\n")
    object.__setattr__(task, "timeout_seconds", 2)
    assert run_solution(task, slow).status == TIMEOUT


def test_run_command_writes_reports(tmp_path):
    subs = tmp_path / "subs"
    shutil.copytree(ROOT / "examples" / "sample_run" / "submissions", subs)
    out = tmp_path / "out"
    assert main(["run", "--submissions", str(subs), "--out", str(out),
                 "--task", "001_token_bucket", "--task", "005_invoice_totals"]) == 0
    data = json.loads((out / "results.json").read_text())
    assert data["summary"]["solved"] == 1
    assert "005_invoice_totals" in (out / "report.md").read_text()
