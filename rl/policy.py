from __future__ import annotations

import json
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from autodev.llm import LLMClient
from autodev.prompts import SYSTEM_PROMPT
from autodev.protocol import ACTION_SCHEMA, ProtocolError, parse_action
from rl.env import CodingEnvironment


@dataclass(frozen=True)
class PolicyEpisode:
    reward: float
    terminated: bool
    truncated: bool
    steps: int
    prompt_tokens: int
    completion_tokens: int
    seconds: float
    info: dict[str, Any]


def run_policy_episode(
    llm: LLMClient,
    env: CodingEnvironment,
    task_id: str,
    *,
    split: str,
    temperature: float,
    focus: str | None = None,
    selector: Callable[[dict[str, Any]], tuple[float, str | None]] | None = None,
) -> PolicyEpisode:
    observation, _ = env.reset(task_id, split=split)
    if selector is not None:
        temperature, focus = selector(observation)
    task_prompt = observation["goal"]
    if focus:
        task_prompt += f"\n\nFocus for this attempt: {focus}"
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": task_prompt},
    ]
    prompt_tokens = 0
    completion_tokens = 0
    started = time.monotonic()
    result_info: dict[str, Any] = {}
    reward = 0.0
    terminated = False
    truncated = False
    steps = 0
    for _ in range(env.max_steps):
        steps += 1
        response = llm.chat(
            messages[:2] + messages[2:][-20:],
            schema=ACTION_SCHEMA,
            temperature=temperature,
        )
        prompt_tokens += response.prompt_tokens
        completion_tokens += response.completion_tokens
        messages.append({"role": "assistant", "content": response.content})
        try:
            action = parse_action(response.content)
            observation, reward, terminated, truncated, result_info = env.step(action)
        except ProtocolError as exc:
            observation, reward, terminated, truncated, result_info = env.step(
                {"invalid_action": str(exc)}
            )
        messages.append(
            {
                "role": "user",
                "content": "OBSERVATION:\n"
                + json.dumps(observation, ensure_ascii=False),
            }
        )
        if terminated or truncated:
            break
    else:
        observation, reward, terminated, truncated, result_info = env.step(
            {"thought": "Step limit reached.", "action": "finish", "summary": "step limit"}
        )
        truncated = True
    return PolicyEpisode(
        reward=reward,
        terminated=terminated,
        truncated=truncated,
        steps=steps,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        seconds=time.monotonic() - started,
        info=result_info,
    )
