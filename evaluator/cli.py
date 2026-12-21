"""Command line entry point.

    python -m evaluator list
    python -m evaluator prompt --task ID
    python -m evaluator validate [--task ID ...]
    python -m evaluator run --submissions DIR [--out DIR] [--label NAME] [--task ID ...]

`validate` checks the benchmark itself: every reference solution must pass all hidden
tests, and every known-bad solution in `negatives/` must fail at least one test.

`run` grades a model's answers. DIR holds one folder per task id, each with the
model's `solution.py`.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .report import render_markdown, write_json
from .runner import PASS, run_solution
from .tasks import TaskDefinitionError, load_tasks


def cmd_list(args: argparse.Namespace) -> int:
    for t in load_tasks(args.task):
        print(f"{t.id:<26} {t.difficulty:<7} {t.title}")
    return 0


def cmd_prompt(args: argparse.Namespace) -> int:
    """Print what a model is shown: the prompt only, never tests or reference."""
    for t in load_tasks(args.task):
        print((t.path / "prompt.md").read_text(encoding="utf-8"))
        print(f"Answer with the full contents of `{t.entrypoint}` in one Python code block.\n")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    ok = True
    for task in load_tasks(args.task):
        ref = run_solution(task, task.reference)
        ref_ok = ref.status == PASS
        ok &= ref_ok
        print(f"[{'ok' if ref_ok else 'BROKEN'}] {task.id}: reference {ref.passed}/{ref.total}"
              + ("" if ref_ok else f" ({ref.status} {ref.detail})"))
        for t in ref.failing_tests():
            print(f"        reference fails {t.name}: {t.message}")
        if not task.negatives:
            print(f"        warning: {task.id} has no negative solutions")
        for neg in task.negatives:
            res = run_solution(task, neg)
            caught = res.status != PASS
            ok &= caught
            names = ", ".join(t.name for t in res.failing_tests()[:3])
            how = names or res.status
            print(f"        [{'caught' if caught else 'MISSED'}] negatives/{neg.name}: "
                  f"{res.passed}/{res.total} passed; caught by {how}")
    print("\nBenchmark is valid." if ok else "\nBenchmark has problems (see above).")
    return 0 if ok else 1


def cmd_run(args: argparse.Namespace) -> int:
    submissions = Path(args.submissions)
    out = Path(args.out) if args.out else submissions.parent
    out.mkdir(parents=True, exist_ok=True)
    results = []
    for task in load_tasks(args.task):
        res = run_solution(task, submissions / task.id / task.entrypoint)
        print(f"{task.id:<26} {res.status:<8} {res.passed}/{res.total}")
        results.append(res)
    write_json(results, out / "results.json", args.label)
    (out / "report.md").write_text(render_markdown(results, args.label), encoding="utf-8")
    solved = sum(r.status == PASS for r in results)
    print(f"\nSolved {solved}/{len(results)}. Report: {out / 'report.md'}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="evaluator", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("list", "prompt", "validate", "run"):
        p = sub.add_parser(name)
        p.add_argument("--task", action="append", help="limit to this task id (repeatable)")
        if name == "run":
            p.add_argument("--submissions", required=True, help="folder with <task_id>/solution.py")
            p.add_argument("--out", help="where to write results.json and report.md")
            p.add_argument("--label", default="submission", help="name shown in the report")
    args = parser.parse_args(argv)
    try:
        return {"list": cmd_list, "prompt": cmd_prompt, "validate": cmd_validate, "run": cmd_run}[args.command](args)
    except TaskDefinitionError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
