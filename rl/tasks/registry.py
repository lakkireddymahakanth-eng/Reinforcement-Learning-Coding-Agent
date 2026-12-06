from __future__ import annotations

import json
import shutil
from dataclasses import dataclass
from pathlib import Path

DEFAULT_TASK_ROOT = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Task:
    task_id: str
    split: str
    problem_id: str
    prompt: str
    starter_dir: Path
    visible_tests_dir: Path
    hidden_tests_dir: Path


def load_task(task_id: str, split: str, root: Path = DEFAULT_TASK_ROOT) -> Task:
    if split not in {"train", "eval"}:
        raise ValueError("split must be 'train' or 'eval'.")
    task_dir = (root / split / task_id).resolve()
    if root.resolve() not in task_dir.parents:
        raise ValueError("Task path escapes the dataset root.")
    metadata = json.loads((task_dir / "metadata.json").read_text(encoding="utf-8"))
    if metadata.get("task_id") != task_id or metadata.get("split") != split:
        raise ValueError(f"Task metadata mismatch for {task_id}.")
    return Task(
        task_id=task_id,
        split=split,
        problem_id=metadata["problem_id"],
        prompt=(task_dir / "prompt.md").read_text(encoding="utf-8"),
        starter_dir=task_dir / "starter",
        visible_tests_dir=task_dir / "visible_tests",
        hidden_tests_dir=task_dir / "hidden_tests",
    )


def install_visible_task(task: Task, workspace: Path) -> set[str]:
    workspace = workspace.resolve()
    if not workspace.is_dir():
        raise FileNotFoundError(f"Episode workspace does not exist: {workspace}")
    visible_names = set()
    for source_root in (task.starter_dir, task.visible_tests_dir):
        for source in source_root.rglob("*"):
            if (
                not source.is_file()
                or source.suffix in {".pyc", ".pyo"}
                or {"__pycache__", ".pytest_cache"}.intersection(source.parts)
            ):
                continue
            relative = source.relative_to(source_root)
            destination = workspace / relative
            resolved_destination = destination.resolve()
            if (
                workspace not in resolved_destination.parents
                and resolved_destination != workspace
            ):
                raise ValueError(f"Visible task file escapes workspace: {relative}")
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, destination)
            if source_root == task.visible_tests_dir:
                visible_names.add(destination.relative_to(workspace).as_posix())
    return visible_names
