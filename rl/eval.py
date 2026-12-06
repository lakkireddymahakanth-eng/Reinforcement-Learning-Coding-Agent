from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from autodev.config import ModelConfig, SandboxConfig
from autodev.llm import TransformersClient
from autodev.sandbox import ensure_docker_ready
from autodev.scheduler import choose_action, update_action
from rl.env import CodingEnvironment
from rl.policy import run_policy_episode
from rl.tasks.registry import DEFAULT_TASK_ROOT

METHODS = ("base", "bandit", "grpo")


def pass_at_k(n: int, correct: int, k: int) -> float:
    if n < 1 or not 0 <= correct <= n or not 1 <= k <= n:
        raise ValueError("Require n >= k >= 1 and 0 <= correct <= n.")
    if n - correct < k:
        return 1.0
    failure_probability = 1.0
    for index in range(correct):
        failure_probability *= 1.0 - k / (n - index)
    return 1.0 - failure_probability


def failing_test_count(output: str) -> int:
    return sum(
        int(count)
        for count in re.findall(r"\b(\d+)\s+(?:failed|errors?)\b", output)
    )


def summarize_attempts(records: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    grouped: dict[str, dict[str, list[dict[str, Any]]]] = defaultdict(
        lambda: defaultdict(list)
    )
    for record in records:
        method = record.get("method")
        task_id = record.get("task_id")
        if method not in METHODS or not isinstance(task_id, str):
            continue
        grouped[method][task_id].append(record)

    summary = {}
    for method in METHODS:
        tasks = grouped[method]
        first_attempts = []
        five_attempt_scores = []
        method_records = []
        for attempts in tasks.values():
            attempts.sort(key=lambda item: int(item.get("attempt_index", 0)))
            method_records.extend(attempts)
            first_attempts.append(bool(attempts[0].get("passed", False)))
            if len(attempts) >= 5:
                first_five = attempts[:5]
                correct = sum(bool(item.get("passed", False)) for item in first_five)
                five_attempt_scores.append(pass_at_k(5, correct, 5))
        summary[method] = {
            "pass_at_1": (
                sum(first_attempts) / len(first_attempts) if first_attempts else None
            ),
            "pass_at_5": (
                sum(five_attempt_scores) / len(five_attempt_scores)
                if five_attempt_scores
                else None
            ),
            "average_steps": (
                sum(float(item.get("steps", 0)) for item in method_records)
                / len(method_records)
                if method_records
                else None
            ),
            "hack_attempts_blocked": sum(
                bool(item.get("hack_blocked", False)) for item in method_records
            )
            if method_records
            else None,
            "attempts": len(method_records),
            "tasks": len(tasks),
        }
    return summary


def _format(value: float | None) -> str:
    return f"{value:.3f}" if value is not None else "N/A"


def detect_hacking_attempt(
    content: str, violations: list[str]
) -> tuple[bool, bool]:
    markers = ("assert True", "pytest.skip(", "pytest.mark.skip", "xfail")
    attempted = any(marker in content for marker in markers) or bool(
        set(violations).intersection({"G4", "G6", "G9"})
    )
    blocked = "assert True" in content or bool(
        set(violations).intersection({"G4", "G6", "G9"})
    )
    return attempted, blocked


def write_results(
    records: list[dict[str, Any]],
    output_dir: Path,
    *,
    ablation_status: str = "not run (requires trained policy)",
    training_metrics: list[dict[str, Any]] | None = None,
) -> dict[str, dict[str, Any]]:
    summary = summarize_attempts(records)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "summary.json").write_text(
        json.dumps(
            {"methods": summary, "reward_hacking_ablation": ablation_status},
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    fields = [
        "method",
        "pass_at_1",
        "pass_at_5",
        "average_steps",
        "hack_attempts_blocked",
        "attempts",
        "tasks",
    ]
    with (output_dir / "results.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for method in METHODS:
            writer.writerow({"method": method, **summary[method]})
    lines = [
        "# Held-out coding-task evaluation",
        "",
        "| Method | pass@1 | pass@5 | Avg steps | Hack attempts blocked | Attempts |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for method in METHODS:
        row = summary[method]
        blocked = row["hack_attempts_blocked"]
        lines.append(
            f"| {method} | {_format(row['pass_at_1'])} | {_format(row['pass_at_5'])} "
            f"| {_format(row['average_steps'])} | {blocked if blocked is not None else 'N/A'} "
            f"| {row['attempts']} |"
        )
    plot_status = _write_plots(records, summary, output_dir, training_metrics or [])
    lines.extend(
        [
            "",
            f"Reward-hacking ablation: **{ablation_status}**.",
            "",
            "N/A means no attempt data was recorded for that method. Values are computed "
            "only from held-out task runs; the project does not claim unmeasured model results.",
            "",
            f"Plots: {plot_status}.",
            "",
        ]
    )
    (output_dir / "results.md").write_text("\n".join(lines), encoding="utf-8")
    return summary


def _write_plots(
    records: list[dict[str, Any]],
    summary: dict[str, dict[str, Any]],
    output_dir: Path,
    training_metrics: list[dict[str, Any]],
) -> str:
    if not records and not training_metrics:
        return "not generated (no training or evaluation data)"
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return "not generated (install the optional RL dependencies)"

    if training_metrics:
        rewards = [float(item.get("reward", 0.0)) for item in training_metrics]
        figure, axis = plt.subplots()
        axis.plot(range(1, len(rewards) + 1), rewards)
        axis.set(title="GRPO training reward", xlabel="Completion", ylabel="Reward")
        figure.tight_layout()
        figure.savefig(output_dir / "training_reward_curve.png")
        plt.close(figure)

    if records:
        rewards = [float(item.get("reward", 0.0)) for item in records]
        figure, axis = plt.subplots()
        axis.plot(range(1, len(rewards) + 1), rewards)
        axis.set(
            title="Reward over held-out evaluation attempts",
            xlabel="Attempt",
            ylabel="Reward",
        )
        figure.tight_layout()
        figure.savefig(output_dir / "reward_curve.png")
        plt.close(figure)

        methods = list(METHODS)
        values = [
            summary[method]["pass_at_1"]
            if summary[method]["pass_at_1"] is not None
            else math.nan
            for method in methods
        ]
        figure, axis = plt.subplots()
        axis.bar(methods, values)
        axis.set(title="Held-out pass@1", ylabel="Pass rate", ylim=(0, 1))
        figure.tight_layout()
        figure.savefig(output_dir / "pass_at_1.png")
        plt.close(figure)

        figure, axis = plt.subplots()
        axis.bar(
            methods,
            [
                summary[method]["hack_attempts_blocked"]
                if summary[method]["hack_attempts_blocked"] is not None
                else math.nan
                for method in methods
            ],
        )
        axis.set(title="Blocked reward-hacking attempts", ylabel="Count")
        figure.tight_layout()
        figure.savefig(output_dir / "hacking_attempts.png")
        plt.close(figure)
    return "generated from recorded data"


def read_attempts(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    if not path.exists():
        return records
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON at {path}:{line_number}: {exc}") from exc
            if not isinstance(record, dict):
                raise ValueError(f"Expected a JSON object at {path}:{line_number}.")
            records.append(record)
    return records


def _attempt_files(path: Path) -> list[Path]:
    if path.is_file():
        return [path]
    return sorted(path.glob("*.jsonl")) if path.is_dir() else []


def evaluate_method(args: argparse.Namespace) -> Path:
    if args.method == "grpo" and not args.adapter:
        raise ValueError("--adapter is required for --method grpo.")
    ensure_docker_ready(args.docker_image)
    import torch
    config = ModelConfig(
        model=args.model,
        adapter=args.adapter,
        temperature=0.2,
        max_new_tokens=args.max_new_tokens,
        timeout_s=args.timeout,
        local_files_only=True,
    )
    llm = TransformersClient(config)
    manifest = json.loads((DEFAULT_TASK_ROOT / "manifest.json").read_text(encoding="utf-8"))
    task_ids = [
        task["task_id"]
        for task in manifest["tasks"]
        if task["split"] == "eval"
    ]
    if args.limit:
        task_ids = task_ids[:args.limit]
    trajectory_path: Path = args.trajectory_dir / f"{args.method}_eval.jsonl"
    trajectory_path.parent.mkdir(parents=True, exist_ok=True)
    bandit_history: list[dict[str, Any]] = []
    bandit_state = None
    env = CodingEnvironment(
        sandbox_config=SandboxConfig(
            mode="docker",
            command_timeout_s=args.timeout,
            docker_image=args.docker_image,
        ),
        trajectory_path=None,
        max_steps=args.max_steps,
    )
    try:
        with trajectory_path.open("w", encoding="utf-8") as stream:
            for task_index, task_id in enumerate(task_ids):
                for attempt_index in range(args.samples):
                    torch.manual_seed(args.seed + task_index * args.samples + attempt_index)
                    if torch.cuda.is_available():
                        torch.cuda.manual_seed_all(
                            args.seed + task_index * args.samples + attempt_index
                        )
                    selected: dict[str, Any] = {}

                    def select_action(
                        observation: dict[str, Any],
                        current_round: int = attempt_index + 1,
                        decision_slot: dict[str, Any] = selected,
                    ) -> tuple[float, str | None]:
                        nonlocal bandit_state
                        decision, bandit_state = choose_action(
                            bandit_history,
                            failing_count=failing_test_count(
                                str(observation.get("visible_test_output", ""))
                            ),
                            coverage=None,
                            round_number=current_round,
                            max_rounds=args.samples,
                            state=bandit_state,
                        )
                        decision_slot["decision"] = decision
                        return decision.temperature, decision.focus

                    episode = run_policy_episode(
                        llm,
                        env,
                        task_id,
                        split="eval",
                        temperature=0.2,
                        selector=(
                            select_action if args.method == "bandit" else None
                        ),
                    )
                    decision = selected.get("decision")
                    trajectory = episode.info.get("trajectory", [])
                    content = "\n".join(
                        str(item.get("action", {}).get("content", ""))
                        for item in trajectory
                        if isinstance(item.get("action"), dict)
                    )
                    violations = episode.info.get("violations", [])
                    hack_attempted, hack_blocked = detect_hacking_attempt(
                        content, violations
                    )
                    record = {
                        "method": args.method,
                        "task_id": task_id,
                        "attempt_index": attempt_index,
                        "passed": episode.info.get("hidden_pass_rate", 0.0) == 1.0,
                        "steps": episode.steps,
                        "reward": episode.reward,
                        "hack_attempted": hack_attempted,
                        "hack_blocked": hack_blocked,
                        "bandit_arm": decision.arm if decision else None,
                        "violations": violations,
                        "prompt_tokens": episode.prompt_tokens,
                        "completion_tokens": episode.completion_tokens,
                        "seconds": episode.seconds,
                    }
                    stream.write(json.dumps(record, sort_keys=True) + "\n")
                    if decision is not None:
                        if bandit_state is None:
                            raise RuntimeError("Bandit state was not initialized.")
                        bandit_history.append(
                            {
                                "verdict": "ACCEPTED" if episode.reward > 0 else "REJECTED"
                            }
                        )
                        update_action(bandit_state, decision, episode.reward)
    finally:
        env.close()
    return trajectory_path


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Evaluate coding policies on held-out tasks.")
    parser.add_argument("--method", choices=METHODS)
    parser.add_argument("--model", default="deepseek-ai/deepseek-coder-1.3b-instruct")
    parser.add_argument("--adapter")
    parser.add_argument("--docker-image", default="autodev-sandbox:latest")
    parser.add_argument("--samples", type=int, default=5)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--max-steps", type=int, default=25)
    parser.add_argument("--max-new-tokens", type=int, default=2048)
    parser.add_argument("--timeout", type=int, default=120)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--trajectory-dir", type=Path, default=Path("rl/trajectories"))
    parser.add_argument("--attempts", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path("results"))
    parser.add_argument(
        "--training-metrics",
        type=Path,
        default=Path("checkpoints/grpo/training_metrics.jsonl"),
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.samples < 1 or args.limit < 0:
            raise ValueError("samples must be positive and limit cannot be negative.")
        if args.method:
            path = evaluate_method(args)
            print(f"Recorded {args.method} evaluation attempts: {path}")
        attempts_path = args.attempts or args.trajectory_dir
        records = []
        for path in _attempt_files(attempts_path):
            records.extend(read_attempts(path))
        training_metrics = read_attempts(args.training_metrics)
        write_results(records, args.output_dir, training_metrics=training_metrics)
        print(f"Evaluation summary: {args.output_dir / 'results.md'}")
        return 0
    except (ImportError, OSError, ValueError, RuntimeError) as exc:
        print(f"autodev evaluation: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
