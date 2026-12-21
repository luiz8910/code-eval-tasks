"""Render evaluation results as JSON and Markdown."""

from __future__ import annotations

import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

from .runner import PASS, RunResult
from .tasks import DIFFICULTIES

ICONS = {"pass": "PASS", "fail": "FAIL", "error": "ERROR", "timeout": "TIMEOUT", "missing": "MISSING"}


def summary(results: list[RunResult]) -> dict:
    by_difficulty: dict[str, list[RunResult]] = defaultdict(list)
    for r in results:
        by_difficulty[r.difficulty].append(r)
    solved = sum(r.status == PASS for r in results)
    return {
        "tasks": len(results),
        "solved": solved,
        "pass_rate": round(solved / len(results), 4) if results else 0.0,
        "mean_test_score": round(sum(r.score for r in results) / len(results), 4) if results else 0.0,
        "by_difficulty": {
            d: {"tasks": len(rs), "solved": sum(r.status == PASS for r in rs)}
            for d, rs in sorted(by_difficulty.items(), key=lambda kv: DIFFICULTIES.index(kv[0]))
        },
    }


def write_json(results: list[RunResult], path: Path, label: str) -> None:
    payload = {
        "label": label,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "summary": summary(results),
        "results": [r.to_dict() for r in results],
    }
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def render_markdown(results: list[RunResult], label: str) -> str:
    s = summary(results)
    lines = [
        f"# Evaluation report: {label}",
        "",
        f"**Solved {s['solved']}/{s['tasks']} tasks** (strict pass@1: every hidden test must pass). "
        f"Mean per-task test score: {s['mean_test_score']:.0%}.",
        "",
        "| Difficulty | Solved |",
        "|---|---|",
    ]
    for diff, d in s["by_difficulty"].items():
        lines.append(f"| {diff} | {d['solved']}/{d['tasks']} |")
    lines += ["", "| Task | Difficulty | Result | Tests passed |", "|---|---|---|---|"]
    for r in results:
        lines.append(f"| `{r.task_id}` | {r.difficulty} | {ICONS[r.status]} | {r.passed}/{r.total} |")

    problems = [r for r in results if r.status != PASS]
    if problems:
        lines += ["", "## What went wrong", ""]
        for r in problems:
            lines.append(f"### `{r.task_id}`: {ICONS[r.status]}")
            if r.detail:
                lines.append(f"- {r.detail}")
            for t in r.failing_tests():
                msg = f": {t.message}" if t.message else ""
                lines.append(f"- `{t.name}`{msg}")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"
