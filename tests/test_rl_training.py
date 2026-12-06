import json
from pathlib import Path

from rl.tasks.registry import DEFAULT_TASK_ROOT
from rl.train_grpo import (
    build_training_rows,
    completion_text,
    make_reward_function,
)


def test_training_rows_use_only_train_tasks_and_visible_context():
    rows = build_training_rows(limit=1)
    assert len(rows) == 1
    for row in rows:
        assert row["task_id"] == "sum-positive-000"
        prompt = row["prompt"][1]["content"]
        assert "Visible starter files and tests:" in prompt
        assert "hidden_tests" not in prompt


def test_completion_text_accepts_trainer_completion_shapes():
    assert completion_text("plain text") == "plain text"
    assert completion_text({"content": "completion"}) == "completion"
    assert completion_text([{"role": "assistant", "content": "chat completion"}]) == (
        "chat completion"
    )


def test_reward_callback_runs_hidden_tests_and_logs_reward(tmp_path: Path):
    task_id = "sum-positive-000"
    reference = (
        DEFAULT_TASK_ROOT
        / "train"
        / task_id
        / "reference"
        / "solution.py"
    ).read_text(encoding="utf-8")
    reward_function, env = make_reward_function(
        sandbox_mode="restricted",
        timeout=20,
        trajectory_path=tmp_path / "trajectory.jsonl",
        metrics_path=tmp_path / "metrics.jsonl",
    )
    completion = json.dumps(
        {
            "thought": "Implement the requested function.",
            "action": "write_file",
            "path": "solution.py",
            "content": reference,
        }
    )
    try:
        rewards = reward_function(
            prompts=["prompt"],
            completions=[{"role": "assistant", "content": completion}],
            task_id=[task_id],
        )
    finally:
        env.close()
    assert rewards[0] > 0
    metric = json.loads((tmp_path / "metrics.jsonl").read_text(encoding="utf-8"))
    assert metric["task_id"] == task_id
    assert metric["reward"] == rewards[0]


def test_reward_callback_gives_invalid_completion_zero(tmp_path: Path):
    reward_function, env = make_reward_function(
        sandbox_mode="restricted",
        metrics_path=tmp_path / "metrics.jsonl",
    )
    try:
        assert reward_function(
            prompts=["prompt"],
            completions=["not valid action JSON"],
            task_id=["sum-positive-000"],
        ) == [0.0]
    finally:
        env.close()
