"""Loading and validating task definitions."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TASKS_DIR = REPO_ROOT / "tasks"

REQUIRED_FILES = ("task.toml", "prompt.md", "rubric.md", "reference/solution.py")
DIFFICULTIES = ("easy", "medium", "hard")


class TaskDefinitionError(Exception):
    """Raised when a task folder does not follow the authoring format."""


@dataclass(frozen=True)
class Task:
    id: str
    title: str
    difficulty: str
    tags: tuple[str, ...]
    timeout_seconds: float
    path: Path
    entrypoint: str = "solution.py"
    skills: tuple[str, ...] = field(default_factory=tuple)

    @property
    def tests_dir(self) -> Path:
        return self.path / "tests"

    @property
    def reference(self) -> Path:
        return self.path / "reference" / self.entrypoint

    @property
    def negatives(self) -> list[Path]:
        folder = self.path / "negatives"
        return sorted(folder.glob("*.py")) if folder.is_dir() else []


def load_task(path: Path) -> Task:
    missing = [name for name in REQUIRED_FILES if not (path / name).is_file()]
    if not (path / "tests").is_dir() or not list((path / "tests").glob("test_*.py")):
        missing.append("tests/test_*.py")
    if missing:
        raise TaskDefinitionError(f"{path.name}: missing {', '.join(missing)}")

    with open(path / "task.toml", "rb") as fh:
        meta = tomllib.load(fh)

    for key in ("id", "title", "difficulty", "timeout_seconds"):
        if key not in meta:
            raise TaskDefinitionError(f"{path.name}: task.toml is missing '{key}'")
    if meta["id"] != path.name:
        raise TaskDefinitionError(f"{path.name}: id '{meta['id']}' does not match folder name")
    if meta["difficulty"] not in DIFFICULTIES:
        raise TaskDefinitionError(f"{path.name}: difficulty must be one of {DIFFICULTIES}")

    return Task(
        id=meta["id"],
        title=meta["title"],
        difficulty=meta["difficulty"],
        tags=tuple(meta.get("tags", ())),
        timeout_seconds=float(meta["timeout_seconds"]),
        path=path,
        entrypoint=meta.get("entrypoint", "solution.py"),
        skills=tuple(meta.get("skills", ())),
    )


def load_tasks(selected: list[str] | None = None) -> list[Task]:
    tasks = [load_task(p) for p in sorted(TASKS_DIR.iterdir()) if p.is_dir()]
    if selected:
        wanted = set(selected)
        unknown = wanted - {t.id for t in tasks}
        if unknown:
            raise TaskDefinitionError(f"unknown task id(s): {', '.join(sorted(unknown))}")
        tasks = [t for t in tasks if t.id in wanted]
    return tasks
