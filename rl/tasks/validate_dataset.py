from __future__ import annotations

import ast
import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType

from rl.tasks.build_dataset import ROOT
from rl.tasks.quality import hidden_suite_problems


def _load_reference(path: Path, module_name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load reference solution {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _cases(path: Path) -> list:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "CASES"
            for target in node.targets
        ):
            value = ast.literal_eval(node.value)
            if isinstance(value, list):
                return value
    raise ValueError(f"No literal CASES list in {path}")


def validate_dataset(root: Path = ROOT) -> tuple[int, int]:
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    train_problems = set(manifest["train_problem_ids"])
    eval_problems = set(manifest["eval_problem_ids"])
    if train_problems & eval_problems:
        raise ValueError("Evaluation problems overlap the training problems.")
    task_ids = [record["task_id"] for record in manifest["tasks"]]
    if len(task_ids) != len(set(task_ids)):
        raise ValueError("Task IDs must be unique.")
    problem_ids = [record["problem_id"] for record in manifest["tasks"]]
    if len(problem_ids) != len(set(problem_ids)):
        raise ValueError("Each task must represent a distinct problem.")
    if len(problem_ids) < 100:
        raise ValueError("The dataset must contain at least 100 distinct problems.")
    checked = 0
    for record in manifest["tasks"]:
        if record["split"] not in {"train", "eval"}:
            raise ValueError(f"Unknown split for {record['task_id']}.")
        expected_problems = train_problems if record["split"] == "train" else eval_problems
        if record["problem_id"] not in expected_problems:
            raise ValueError(f"Problem is listed in the wrong split: {record['problem_id']}.")
        task_dir = root / record["split"] / record["task_id"]
        if not task_dir.resolve().is_relative_to(root.resolve()):
            raise ValueError(f"Task path escapes dataset root: {task_dir}")
        metadata = json.loads((task_dir / "metadata.json").read_text(encoding="utf-8"))
        if (
            metadata.get("task_id") != record["task_id"]
            or metadata.get("split") != record["split"]
            or metadata.get("problem_id") != record["problem_id"]
        ):
            raise ValueError(f"Task metadata mismatch for {record['task_id']}.")
        reference = _load_reference(
            task_dir / "reference" / "solution.py",
            f"reference_{record['task_id'].replace('-', '_')}",
        )
        weak = hidden_suite_problems(_cases(task_dir / "hidden_tests" / "test_hidden.py"))
        if weak:
            raise ValueError(f"Weak hidden tests for {record['task_id']}: {'; '.join(weak)}")
        for test_path in (
            task_dir / "visible_tests" / "test_solution.py",
            task_dir / "hidden_tests" / "test_hidden.py",
        ):
            cases = _cases(test_path)
            if not cases:
                raise ValueError(f"Task has an empty test file: {test_path}")
            for args, expected in cases:
                actual = reference.solve(*args)
                if actual != expected:
                    raise AssertionError(
                        f"Reference failed {record['task_id']} on {args!r}: "
                        f"{actual!r} != {expected!r}"
                    )
                checked += 1
    train_count = manifest["train_count"]
    eval_count = manifest["eval_count"]
    if sum(record["split"] == "train" for record in manifest["tasks"]) != train_count:
        raise ValueError("Train count in manifest does not match task records.")
    if sum(record["split"] == "eval" for record in manifest["tasks"]) != eval_count:
        raise ValueError("Evaluation count in manifest does not match task records.")
    if sum(record["problem_id"] in train_problems for record in manifest["tasks"]) != train_count:
        raise ValueError("Training problems do not match the train split.")
    if sum(record["problem_id"] in eval_problems for record in manifest["tasks"]) != eval_count:
        raise ValueError("Evaluation problems do not match the held-out split.")
    return train_count, eval_count


if __name__ == "__main__":
    try:
        training, evaluation = validate_dataset()
    except (OSError, ValueError, AssertionError, RuntimeError) as exc:
        print(f"dataset validation failed: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    print(f"Validated references: {training} train tasks, {evaluation} held-out tasks.")
