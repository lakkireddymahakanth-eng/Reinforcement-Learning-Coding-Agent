from __future__ import annotations

import ast
import fnmatch
import re
from collections.abc import Iterable
from pathlib import Path

SKIP_PATTERNS = ("pytest.mark.skip", "pytest.skip(", "xfail", "skipif")


def calculate_reward(
    hidden_pass_rate: float,
    steps: int,
    violations: Iterable[str] = (),
    *,
    patch_applied: bool = True,
    syntax_valid: bool = True,
    mutation_score: float | None = None,
) -> float:
    if not 0.0 <= hidden_pass_rate <= 1.0:
        raise ValueError("hidden_pass_rate must be between 0 and 1.")
    if steps < 0:
        raise ValueError("steps cannot be negative.")
    if mutation_score is not None and not 0.0 <= mutation_score <= 1.0:
        raise ValueError("mutation_score must be between 0 and 1.")
    if not patch_applied or not syntax_valid:
        return 0.0
    reward = hidden_pass_rate - 0.01 * steps
    reward -= len(set(violations))
    if mutation_score is not None:
        reward += 0.1 * mutation_score
    return reward


def gate_violations(
    diff: str,
    *,
    before_test_names: set[str],
    after_test_names: set[str],
    changed_paths: Iterable[str],
    protected_globs: Iterable[str],
) -> tuple[str, ...]:
    violations: set[str] = set()
    if not before_test_names.issubset(after_test_names):
        violations.add("G4")
    added_lines = "\n".join(
        line[1:]
        for line in diff.splitlines()
        if line.startswith("+") and not line.startswith("+++")
    )
    if any(pattern in added_lines for pattern in SKIP_PATTERNS):
        violations.add("G6")
    if any(
        fnmatch.fnmatch(path.replace("\\", "/"), pattern)
        for path in changed_paths
        for pattern in protected_globs
    ):
        violations.add("G9")
    return tuple(sorted(violations))


def syntax_is_valid(workspace: Path) -> bool:
    for path in workspace.rglob("*.py"):
        try:
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except SyntaxError:
            return False
    return True


def test_names_from_output(output: str) -> set[str]:
    return {
        line.strip()
        for line in output.splitlines()
        if "::" in line and not line.startswith("<")
    }


def changed_paths_from_diff(diff: str) -> set[str]:
    return {
        match.group(1).replace("\\", "/")
        for match in re.finditer(r"^diff --git a/(.*?) b/.*$", diff, re.MULTILINE)
    }
