from __future__ import annotations

import ast
import importlib.util
import re
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class Metrics:
    passed: int
    failed: int
    errors: int
    test_names: frozenset[str]
    assert_count: int
    coverage: float | None = None
    lint_count: int | None = None
    type_errors: int | None = None
    raw_output: str = ""

    def to_dict(self) -> dict:
        data = asdict(self)
        data["test_names"] = sorted(self.test_names)
        return data

    @classmethod
    def from_dict(cls, data: dict) -> Metrics:
        return cls(**{**data, "test_names": frozenset(data.get("test_names", []))})


def _count(pattern: str, text: str) -> int:
    match = re.search(pattern, text)
    return int(match.group(1)) if match else 0


def _run(repo: Path, args: list[str], timeout: int = 180) -> str:
    try:
        result = subprocess.run(args, cwd=repo, capture_output=True, text=True,
                               timeout=timeout, shell=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"ERROR: {exc}"
    return (result.stdout + result.stderr).strip()


def collect_metrics(repo: Path, *, coverage: bool = False, lint: bool = False,
                    types: bool = False) -> Metrics:
    repo = repo.resolve()
    pytest_cmd = [sys.executable, "-m", "pytest", "-q", "--no-header", "-p", "no:cacheprovider"]
    if coverage and importlib.util.find_spec("coverage"):
        pytest_cmd = [sys.executable, "-m", "coverage", "run", "-m", "pytest",
                      "-q", "--no-header", "-p", "no:cacheprovider"]
    raw = _run(repo, pytest_cmd)
    passed = _count(r"(\d+) passed", raw)
    failed = _count(r"(\d+) failed", raw)
    errors = _count(r"(\d+) error", raw)
    names_output = _run(repo, [sys.executable, "-m", "pytest", "--collect-only", "-q"])
    names = frozenset(
        line.strip() for line in names_output.splitlines()
        if "::" in line and not line.startswith("<")
    )
    assertions = 0
    tests_dir = repo / "tests"
    if tests_dir.exists():
        for path in tests_dir.rglob("*.py"):
            try:
                tree = ast.parse(path.read_text(encoding="utf-8"))
            except (OSError, SyntaxError, UnicodeDecodeError):
                continue
            assertions += sum(isinstance(node, ast.Assert) for node in ast.walk(tree))
    coverage_value = None
    if coverage and importlib.util.find_spec("coverage"):
        report = _run(repo, [sys.executable, "-m", "coverage", "report", "--format=total"])
        match = re.search(r"(\d+)%", report)
        coverage_value = float(match.group(1)) if match else 0.0
    lint_count = None
    if lint and shutil.which("ruff"):
        output = _run(repo, ["ruff", "check", "--output-format=concise", "."])
        lint_count = len([line for line in output.splitlines() if ":" in line])
    type_errors = None
    if types and shutil.which("mypy"):
        output = _run(repo, ["mypy", "--no-error-summary", "."])
        type_errors = len(re.findall(r": error:", output))
    return Metrics(passed, failed, errors, names, assertions, coverage_value,
                   lint_count, type_errors, raw[-3000:])
