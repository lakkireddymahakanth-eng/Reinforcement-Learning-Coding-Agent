from __future__ import annotations

import math
from typing import Any

from autodev.bandit import BanditDecision, LinUCB

FOCI = (
    "Fix failing tests or obvious bugs.",
    "Add edge-case and error-path tests, then fix any bugs they reveal.",
    "Add one useful feature that fits the goal, with tests.",
    "Refactor for clarity; add type hints and docstrings without changing behavior.",
    "Improve error handling and input validation, with tests.",
    "Improve performance or robustness of the weakest part.",
    "Improve the README with correct usage examples.",
)
TEMPERATURES = (0.1, 0.2, 0.4)
ARMS = {
    f"focus-{focus_index}-temp-{temperature:.1f}": (focus, temperature)
    for focus_index, focus in enumerate(FOCI)
    for temperature in TEMPERATURES
}
_BANDIT = LinUCB(ARMS)


def build_context(
    history: list[dict[str, Any]],
    *,
    failing_count: int,
    coverage: float | None,
    round_number: int,
    max_rounds: int,
) -> tuple[float, ...]:
    if failing_count < 0 or round_number < 1 or max_rounds < 1:
        raise ValueError("Counts and round numbers must be non-negative and max_rounds positive.")
    if coverage is not None and not 0 <= coverage <= 100:
        raise ValueError("coverage must be a percentage between 0 and 100.")
    last_verdict = history[-1].get("verdict") if history else None
    verdict_signal = 1.0 if last_verdict == "ACCEPTED" else (
        -1.0 if last_verdict == "REJECTED" else 0.0
    )
    coverage_signal = coverage / 100 if coverage is not None else 0.0
    return (
        1.0,
        math.log1p(failing_count),
        coverage_signal,
        min(1.0, round_number / max_rounds),
        verdict_signal,
    )


def choose_action(
    history: list[dict[str, Any]],
    *,
    failing_count: int,
    coverage: float | None,
    round_number: int,
    max_rounds: int,
    state: dict[str, Any] | None = None,
) -> tuple[BanditDecision, dict[str, Any]]:
    context = build_context(
        history,
        failing_count=failing_count,
        coverage=coverage,
        round_number=round_number,
        max_rounds=max_rounds,
    )
    current = state if state is not None else _BANDIT.initial_state()
    return _BANDIT.select(context, current), current


def update_action(
    state: dict[str, Any],
    decision: BanditDecision,
    reward: float,
) -> dict[str, Any]:
    return _BANDIT.update(state, decision, reward)


def pick_focus(history: list[dict], baseline_failed: int = 0) -> str:
    """Compatibility helper; production scheduling uses persisted LinUCB state."""
    decision, _ = choose_action(
        history,
        failing_count=baseline_failed,
        coverage=None,
        round_number=max(1, len(history) + 1),
        max_rounds=max(1, len(history) + 1),
    )
    return decision.focus
