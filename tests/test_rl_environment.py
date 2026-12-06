import json
from pathlib import Path

from rl.env import CodingEnvironment
from rl.tasks.registry import load_task

from autodev.config import SandboxConfig


def test_environment_runs_hidden_tests_and_logs_trajectory(tmp_path: Path):
    task = load_task("sum-positive-000", "train")
    trajectory = tmp_path / "log.jsonl"
    env = CodingEnvironment(
        sandbox_config=SandboxConfig(mode="restricted", command_timeout_s=20),
        trajectory_path=trajectory,
        max_steps=3,
    )
    observation, info = env.reset(task.task_id)
    assert info == {"task_id": task.task_id, "split": "train"}
    assert "hidden_tests" not in str(observation)
    reference = (task.starter_dir.parent / "reference" / "solution.py").read_text(
        encoding="utf-8"
    )
    env.step(
        {
            "thought": "Implement the specified function.",
            "action": "write_file",
            "path": "solution.py",
            "content": reference,
        }
    )
    _, reward, terminated, truncated, result = env.step(
        {"thought": "Submit the implementation.", "action": "finish", "summary": "done"}
    )
    assert terminated and not truncated
    assert reward > 0
    assert result["hidden_pass_rate"] == 1.0
    assert result["hidden_total"] >= 8
    records = [json.loads(line) for line in trajectory.read_text().splitlines()]
    assert records[-1]["reward"] == reward
    assert records[-1]["action"] == "submit"
    env.close()


def test_environment_truncates_at_step_limit(tmp_path: Path):
    env = CodingEnvironment(
        sandbox_config=SandboxConfig(mode="restricted", command_timeout_s=20),
        trajectory_path=tmp_path / "trajectory.jsonl",
        max_steps=1,
    )
    task = load_task("sum-positive-000", "train")
    env.reset(task.task_id)
    _, _, terminated, truncated, _ = env.step(
        {
            "thought": "Read the starter.",
            "action": "read_file",
            "path": "solution.py",
        }
    )
    assert not terminated and truncated
    env.close()
