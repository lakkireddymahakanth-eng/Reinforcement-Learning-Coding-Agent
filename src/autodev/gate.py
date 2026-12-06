from __future__ import annotations

import fnmatch
import re
from dataclasses import dataclass

from autodev.config import GateConfig, SandboxConfig
from autodev.gitops import GitOps
from autodev.metrics import Metrics, collect_metrics

SKIP_PATTERNS = ("pytest.mark.skip", "pytest.skip(", "xfail", "skipif")


@dataclass(frozen=True)
class GateResult:
    verdict: str
    reasons: tuple[str, ...]
    after: Metrics


def evaluate_gate(
    repo,
    before: Metrics,
    git: GitOps,
    config: GateConfig,
    sandbox: SandboxConfig,
    *,
    flaky_rerun: bool = True,
) -> GateResult:
    after = collect_metrics(repo, coverage=config.require_coverage,
                            lint=config.require_lint, types=config.require_types)
    reasons: list[str] = []
    diff = git.diff()
    if not git.status():
        return GateResult("NO_CHANGE", ("G1",), after)
    if after.failed + after.errors > before.failed + before.errors:
        reasons.append("G2")
    if not before.test_names.issubset(after.test_names):
        reasons.append("G4")
    added_lines = "\n".join(
        line[1:] for line in diff.splitlines()
        if line.startswith("+") and not line.startswith("+++")
    )
    if any(pattern in added_lines for pattern in SKIP_PATTERNS):
        reasons.append("G6")
    if config.require_coverage:
        if before.coverage is None or after.coverage is None:
            reasons.append("G7")
        elif after.coverage < before.coverage - config.max_coverage_drop:
            reasons.append("G7")
    if config.require_lint:
        if (
            before.lint_count is None
            or after.lint_count is None
            or after.lint_count > before.lint_count
        ):
            reasons.append("G8-lint")
    if config.require_types:
        if (
            before.type_errors is None
            or after.type_errors is None
            or after.type_errors > before.type_errors
        ):
            reasons.append("G8-types")
    changed_paths = re.findall(r"^diff --git a/(.*?) b/.*$", diff, re.MULTILINE)
    if any(fnmatch.fnmatch(path, pattern) for path in changed_paths
           for pattern in sandbox.protected_globs):
        reasons.append("G9")
    if flaky_rerun and config.flaky_rerun:
        second = collect_metrics(repo, coverage=config.require_coverage,
                                 lint=config.require_lint, types=config.require_types)
        if (second.passed, second.failed, second.errors) != (
            after.passed, after.failed, after.errors
        ):
            reasons.append("G10")
    return GateResult("REJECTED" if reasons else "ACCEPTED", tuple(reasons), after)
