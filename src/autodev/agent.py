from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path

from autodev.llm import LLMClient
from autodev.prompts import SYSTEM_PROMPT
from autodev.protocol import ACTION_SCHEMA, ProtocolError, parse_action
from autodev.tools import ToolExecutor


@dataclass(frozen=True)
class EpisodeResult:
    success: bool
    reason: str
    summary: str
    steps: int
    prompt_tokens: int
    completion_tokens: int
    seconds: float


def run_episode(
    llm: LLMClient,
    tools: ToolExecutor,
    task: str,
    max_steps: int,
    transcript: Path | None = None,
    temperature: float | None = None,
) -> EpisodeResult:
    messages = [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": task}]
    bad_formats = prompt_tokens = completion_tokens = 0
    previous: list[str] = []
    started = time.monotonic()
    transcript_file = transcript.open("a", encoding="utf-8") if transcript else None

    def record(event: dict) -> None:
        if transcript_file:
            transcript_file.write(json.dumps(event, ensure_ascii=False) + "\n")
            transcript_file.flush()

    try:
        for step in range(1, max_steps + 1):
            context = messages[:2] + messages[2:][-20:]
            response = llm.chat(
                context,
                schema=ACTION_SCHEMA,
                temperature=temperature,
            )
            prompt_tokens += response.prompt_tokens
            completion_tokens += response.completion_tokens
            messages.append({"role": "assistant", "content": response.content})
            record({"type": "assistant", "content": response.content, "step": step})
            try:
                action = parse_action(response.content)
            except ProtocolError as exc:
                bad_formats += 1
                observation = f"Invalid action: {exc} Reply with ONE JSON object."
                messages.append({"role": "user", "content": observation})
                record({"type": "observation", "content": observation, "step": step})
                if bad_formats >= 3:
                    return EpisodeResult(False, "bad_format", "", step, prompt_tokens,
                                         completion_tokens, time.monotonic() - started)
                continue
            bad_formats = 0
            signature = action.signature()
            if len(previous) == 2 and previous[-2:] == [signature, signature]:
                nudge = "You are repeating yourself. Try a different approach."
                messages.append({"role": "user", "content": nudge})
                record({"type": "observation", "content": nudge, "step": step})
            if action.name == "finish":
                summary = action.values["summary"]
                record({"type": "finish", "summary": summary, "step": step})
                return EpisodeResult(True, "finished", summary, step, prompt_tokens,
                                     completion_tokens, time.monotonic() - started)
            observation = tools.execute(action)
            messages.append({"role": "user", "content": "OBSERVATION:\n" + observation})
            record({"type": "action", "action": action.name, "arguments": action.values,
                    "observation": observation, "step": step})
            previous.append(signature)
            previous = previous[-2:]
        return EpisodeResult(False, "step_limit", "", max_steps, prompt_tokens,
                             completion_tokens, time.monotonic() - started)
    finally:
        if transcript_file:
            transcript_file.close()
