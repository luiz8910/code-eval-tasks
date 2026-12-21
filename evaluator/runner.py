"""Run a candidate solution against a task's hidden tests in an isolated folder."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .tasks import Task

PASS, FAIL, ERROR, TIMEOUT, MISSING = "pass", "fail", "error", "timeout", "missing"


@dataclass
class TestOutcome:
    name: str
    status: str  # passed | failed | error | skipped
    message: str = ""


@dataclass
class RunResult:
    task_id: str
    difficulty: str
    status: str
    passed: int = 0
    total: int = 0
    duration_seconds: float = 0.0
    tests: list[TestOutcome] = field(default_factory=list)
    detail: str = ""

    @property
    def score(self) -> float:
        return self.passed / self.total if self.total else 0.0

    def failing_tests(self) -> list[TestOutcome]:
        return [t for t in self.tests if t.status in ("failed", "error")]

    def to_dict(self) -> dict:
        data = asdict(self)
        data["score"] = round(self.score, 4)
        return data


def _parse_junit(xml_path: Path) -> list[TestOutcome]:
    outcomes: list[TestOutcome] = []
    root = ET.parse(xml_path).getroot()
    for case in root.iter("testcase"):
        name = case.get("name", "?")
        status, message = "passed", ""
        for child in case:
            if child.tag in ("failure", "error", "skipped"):
                status = {"failure": "failed", "error": "error", "skipped": "skipped"}[child.tag]
                raw = (child.get("message") or "").strip()
                message = raw.splitlines()[0][:200] if raw else ""
                break
        outcomes.append(TestOutcome(name=name, status=status, message=message))
    return outcomes


def run_solution(task: Task, solution: Path, keep_dir: bool = False) -> RunResult:
    """Copy `solution` next to a fresh copy of the hidden tests and run pytest."""
    if not solution.is_file():
        return RunResult(task.id, task.difficulty, MISSING, detail=f"no file at {solution}")

    workdir = Path(tempfile.mkdtemp(prefix=f"eval-{task.id}-"))
    try:
        shutil.copytree(task.tests_dir, workdir / "tests")
        shutil.copy(solution, workdir / task.entrypoint)
        junit = workdir / "junit.xml"
        env = {
            "PATH": os.environ.get("PATH", ""),
            "PYTHONPATH": str(workdir),
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONHASHSEED": "0",
        }
        cmd = [
            sys.executable, "-m", "pytest", "tests", "-q", "-p", "no:cacheprovider",
            f"--junitxml={junit}", "-o", "junit_family=xunit2",
        ]
        started = time.monotonic()
        try:
            proc = subprocess.run(
                cmd, cwd=workdir, env=env, capture_output=True, text=True,
                timeout=task.timeout_seconds,
            )
        except subprocess.TimeoutExpired:
            return RunResult(
                task.id, task.difficulty, TIMEOUT,
                duration_seconds=round(time.monotonic() - started, 3),
                detail=f"exceeded {task.timeout_seconds:g}s",
            )
        duration = round(time.monotonic() - started, 3)

        tests = _parse_junit(junit) if junit.exists() else []
        passed = sum(t.status == "passed" for t in tests)
        total = sum(t.status != "skipped" for t in tests)
        if not tests or proc.returncode in (2, 3, 4):
            # 2 = interrupted / collection error (e.g. SyntaxError, ImportError)
            output = (proc.stdout + proc.stderr).replace(str(workdir), "<sandbox>")
            lines = output.strip().splitlines()
            errors = [ln[1:].strip() for ln in lines if ln.startswith("E ")]
            detail = errors[-1] if errors else " | ".join(lines[-3:])
            return RunResult(task.id, task.difficulty, ERROR, passed, total, duration,
                             [t for t in tests if t.status != "error"], detail=detail[:300])
        status = PASS if passed == total else FAIL
        return RunResult(task.id, task.difficulty, status, passed, total, duration, tests)
    finally:
        if not keep_dir:
            shutil.rmtree(workdir, ignore_errors=True)
