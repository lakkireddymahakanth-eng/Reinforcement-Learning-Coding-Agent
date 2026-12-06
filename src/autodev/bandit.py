from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class BanditDecision:
    arm: str
    focus: str
    temperature: float
    context: tuple[float, ...]


class LinUCB:
    """Small dependency-free contextual LinUCB with JSON-serializable state."""

    def __init__(
        self,
        arms: dict[str, tuple[str, float]],
        *,
        alpha: float = 0.5,
    ):
        if not arms:
            raise ValueError("At least one bandit arm is required.")
        if alpha < 0:
            raise ValueError("alpha must be non-negative.")
        self.arms = arms
        self.alpha = alpha
        self.dimension = 5

    def initial_state(self) -> dict[str, Any]:
        return {
            "version": 1,
            "alpha": self.alpha,
            "dimension": self.dimension,
            "arms": {
                name: {
                    "a": [
                        [1.0 if row == column else 0.0 for column in range(self.dimension)]
                        for row in range(self.dimension)
                    ],
                    "b": [0.0] * self.dimension,
                    "pulls": 0,
                }
                for name in sorted(self.arms)
            },
        }

    def select(
        self,
        context: tuple[float, ...],
        state: dict[str, Any] | None = None,
    ) -> BanditDecision:
        self._validate_context(context)
        current = state if state is not None else self.initial_state()
        self._validate_state(current)
        scored = []
        for name in sorted(self.arms):
            arm_state = current["arms"][name]
            theta = _solve(arm_state["a"], arm_state["b"])
            inverse_context = _solve(arm_state["a"], list(context))
            mean = _dot(theta, context)
            uncertainty = math.sqrt(max(0.0, _dot(context, inverse_context)))
            scored.append((mean + self.alpha * uncertainty, name))
        arm = max(scored, key=lambda item: item[0])[1]
        focus, temperature = self.arms[arm]
        return BanditDecision(arm, focus, temperature, context)

    def update(
        self,
        state: dict[str, Any],
        decision: BanditDecision,
        reward: float,
    ) -> dict[str, Any]:
        self._validate_context(decision.context)
        self._validate_state(state)
        if decision.arm not in self.arms:
            raise ValueError(f"Unknown bandit arm: {decision.arm}")
        if not math.isfinite(reward):
            raise ValueError("reward must be finite.")
        arm_state = state["arms"][decision.arm]
        for row in range(self.dimension):
            arm_state["b"][row] += reward * decision.context[row]
            for column in range(self.dimension):
                arm_state["a"][row][column] += (
                    decision.context[row] * decision.context[column]
                )
        arm_state["pulls"] += 1
        return state

    def _validate_context(self, context: tuple[float, ...]) -> None:
        if len(context) != self.dimension or any(not math.isfinite(x) for x in context):
            raise ValueError(f"context must contain {self.dimension} finite values.")

    def _validate_state(self, state: dict[str, Any]) -> None:
        if state.get("version") != 1 or state.get("dimension") != self.dimension:
            raise ValueError("Unsupported or incompatible LinUCB state.")
        if set(state.get("arms", {})) != set(self.arms):
            raise ValueError("LinUCB state arms do not match the configured arms.")
        for value in state["arms"].values():
            if (
                len(value.get("a", [])) != self.dimension
                or any(len(row) != self.dimension for row in value["a"])
                or len(value.get("b", [])) != self.dimension
            ):
                raise ValueError("Malformed LinUCB state.")


def _dot(left: list[float] | tuple[float, ...], right: list[float] | tuple[float, ...]) -> float:
    return sum(a * b for a, b in zip(left, right, strict=True))


def _solve(matrix: list[list[float]], vector: list[float]) -> list[float]:
    size = len(vector)
    augmented = [list(matrix[row]) + [vector[row]] for row in range(size)]
    for column in range(size):
        pivot = max(range(column, size), key=lambda row: abs(augmented[row][column]))
        if abs(augmented[pivot][column]) < 1e-12:
            raise ValueError("Bandit covariance matrix is singular.")
        augmented[column], augmented[pivot] = augmented[pivot], augmented[column]
        scale = augmented[column][column]
        augmented[column] = [value / scale for value in augmented[column]]
        for row in range(size):
            if row == column:
                continue
            factor = augmented[row][column]
            augmented[row] = [
                value - factor * pivot_value
                for value, pivot_value in zip(
                    augmented[row], augmented[column], strict=True
                )
            ]
    return [augmented[row][-1] for row in range(size)]
