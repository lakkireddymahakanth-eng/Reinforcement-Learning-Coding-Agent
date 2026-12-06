import json
from pathlib import Path
from typing import Any

from rl.env import CodingEnvironment
from rl.policy import run_policy_episode
from rl.tasks.registry import load_task

from autodev.config import SandboxConfig
from autodev.llm import ChatResult


class ScriptedLLM:
    def __init__(self, responses: list[str]):
        self.responses = iter(responses)

    def chat(
        self,
        messages: list[dict[str, str]],
        *,
        schema: dict | None = None,
        temperature: float | None = None,
    ) -> ChatResult:
        return ChatResult(next(self.responses), prompt_tokens=3, completion_tokens=2)


def test_policy_episode_uses_initial_observation_for_selection(tmp_path: Path):
    task = load_task("sum-positive-000", "train")
    reference = (task.starter_dir.parent / "reference" / "solution.py").read_text(
        encoding="utf-8"
    )
    llm = ScriptedLLM(
        [
            json.dumps(
                {
                    "thought": "Implement the goal.",
                    "action": "write_file",
                    "path": "solution.py",
                    "content": reference,
                }
            ),
            json.dumps(
                {
                    "thought": "Submit the solution.",
                    "action": "finish",
                    "summary": "Implemented solution.",
                }
            ),
        ]
    )
    env = CodingEnvironment(
        sandbox_config=SandboxConfig(mode="restricted", command_timeout_s=20),
        trajectory_path=None,
        workspace_root=tmp_path,
        max_steps=3,
    )
    observations: list[dict[str, Any]] = []

    def selector(observation: dict[str, Any]) -> tuple[float, str]:
        observations.append(observation)
        return 0.1, "Fix failing tests."

    try:
        episode = run_policy_episode(
            llm,
            env,
            task.task_id,
            split="train",
            temperature=0.2,
            selector=selector,
        )
    finally:
        env.close()
    assert episode.terminated
    assert episode.reward > 0
    assert episode.steps == 2
    assert len(observations) == 1
    assert observations[0]["visible_test_output"]
