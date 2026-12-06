"""Reward-hacking checks for hidden test suites.

A hidden suite is only a useful reward signal if trivial policies cannot score well
on it. These checks reject suites where a constant answer or an echo of the first
argument passes too many cases.
"""

from __future__ import annotations

from collections.abc import Sequence

MIN_HIDDEN_CASES = 8
MAX_TRIVIAL_PASS_RATE = 0.5  # rounded up to whole cases, so booleans can satisfy it

Case = tuple[Sequence[object], object]

DEFAULT_CONSTANTS: tuple[object, ...] = (None, 0, 1, -1, True, False, "", [], {}, ())


def _safe_equal(left: object, right: object) -> bool:
    try:
        return bool(left == right)
    except Exception:  # noqa: BLE001 - exotic comparisons count as "not equal"
        return False


def trivial_pass_rates(cases: Sequence[Case]) -> dict[str, float]:
    """Return the best pass rate achieved by each family of trivial solutions."""
    if not cases:
        return {"constant": 1.0, "echo-first-argument": 1.0}
    total = len(cases)
    candidates = list(DEFAULT_CONSTANTS) + [expected for _, expected in cases]
    best_constant = max(
        sum(_safe_equal(candidate, expected) for _, expected in cases) / total
        for candidate in candidates
    )
    echo = sum(
        bool(args) and _safe_equal(args[0], expected) for args, expected in cases
    ) / total
    return {"constant": best_constant, "echo-first-argument": echo}


def hidden_suite_problems(cases: Sequence[Case]) -> list[str]:
    """Return human-readable reasons the hidden suite is too weak; empty if fine."""
    problems = []
    if len(cases) < MIN_HIDDEN_CASES:
        problems.append(f"only {len(cases)} hidden cases (need {MIN_HIDDEN_CASES})")
    total = len(cases)
    allowed = -(-int(total * MAX_TRIVIAL_PASS_RATE * 2) // 2) if total else 0
    for name, rate in trivial_pass_rates(cases).items():
        if round(rate * total) > allowed:
            problems.append(f"{name} solution passes {rate:.0%} of hidden cases")
    return problems
