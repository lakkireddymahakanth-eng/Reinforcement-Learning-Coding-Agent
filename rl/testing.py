from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from autodev.sandbox import SandboxRunner


@dataclass(frozen=True)
class HiddenTestResult:
    passed: int
    total: int
    pass_rate: float
    output: str


def run_hidden_tests(
    workspace: Path,
    hidden_tests: Path,
    sandbox: SandboxRunner,
) -> HiddenTestResult:
    if not workspace.is_dir():
        raise FileNotFoundError(f"Episode workspace does not exist: {workspace}")
    if not hidden_tests.is_dir():
        raise FileNotFoundError(f"Hidden test directory does not exist: {hidden_tests}")
    output = sandbox.run_hidden_tests(hidden_tests)
    passed = _count(output, "passed")
    total = sum(_count(output, outcome) for outcome in ("passed", "failed", "error", "skipped"))
    if total == 0:
        return HiddenTestResult(0, total, 0.0, _redact_hidden_paths(output, hidden_tests))
    rate = passed / total
    return HiddenTestResult(
        passed,
        total,
        rate,
        _redact_hidden_paths(output, hidden_tests),
    )


def _count(output: str, outcome: str) -> int:
    match = re.search(rf"\b(\d+) {outcome}\b", output)
    return int(match.group(1)) if match else 0


def _redact_hidden_paths(output: str, hidden_tests: Path) -> str:
    return output.replace(str(hidden_tests.resolve()), "<hidden-tests>")
