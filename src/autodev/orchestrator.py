from __future__ import annotations

import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from autodev.agent import EpisodeResult, run_episode
from autodev.config import AppConfig
from autodev.gate import evaluate_gate
from autodev.gitops import GitOps
from autodev.llm import LLMClient
from autodev.memory import RunMemory
from autodev.metrics import collect_metrics
from autodev.prompts import build_task, improve_task
from autodev.report import generate_report
from autodev.sandbox import create_sandbox
from autodev.scheduler import choose_action, update_action
from autodev.tools import ToolExecutor


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:48] or "project"


def _episode_record(result: EpisodeResult) -> dict:
    return {
        "summary": result.summary, "steps": result.steps,
        "prompt_tokens": result.prompt_tokens, "completion_tokens": result.completion_tokens,
        "seconds": result.seconds, "episode_reason": result.reason,
    }


def run_project(run_dir: Path, goal: str, model_name: str, llm: LLMClient,
                config: AppConfig) -> Path:
    run_dir = run_dir.resolve()
    repo = run_dir / "repo"
    memory = RunMemory(run_dir)
    git = GitOps(repo)
    sandbox = create_sandbox(repo, config.sandbox)
    tools = ToolExecutor(repo, sandbox)
    state = memory.read_state() or {
        "project": run_dir.name, "goal": goal, "model": model_name, "built": False,
        "next_round": 1, "plateau_streak": 0, "rejected_summaries": [],
    }
    if state.get("goal") != goal:
        raise ValueError(f"Goal in {memory.state_path} does not match the requested goal.")
    state.setdefault("started_at", time.time())
    started_at = float(state["started_at"])
    memory.write_state(state)
    if not state.get("built"):
        git.initialize()
        result = run_episode(llm, tools, build_task(goal), config.run.build_steps,
                             memory.transcript_path(0))
        git.commit("M0: baseline build", allow_empty=True)
        state["built"] = True
        state["build"] = _episode_record(result)
        state["baseline_metrics"] = collect_metrics(
            repo, coverage=config.gate.require_coverage,
            lint=config.gate.require_lint, types=config.gate.require_types,
        ).to_dict()
        memory.write_state(state)

    history = memory.history()
    for round_number in range(int(state.get("next_round", 1)), config.run.rounds + 1):
        if (config.run.wall_clock_minutes
                and time.time() - started_at >= config.run.wall_clock_minutes * 60):
            break
        total_tokens = state.get("build", {}).get("prompt_tokens", 0) + state.get("build", {}).get(
            "completion_tokens", 0
        ) + sum(
            item.get("prompt_tokens", 0) + item.get("completion_tokens", 0) for item in history
        )
        if config.run.max_total_tokens and total_tokens >= config.run.max_total_tokens:
            break
        before = collect_metrics(repo, coverage=config.gate.require_coverage,
                                 lint=config.gate.require_lint, types=config.gate.require_types)
        decision, bandit_state = choose_action(
            history,
            failing_count=before.failed + before.errors,
            coverage=before.coverage,
            round_number=round_number,
            max_rounds=max(1, config.run.rounds),
            state=state.get("bandit_state"),
        )
        focus = decision.focus
        task = improve_task(
            goal, before.raw_output, history[-5:], state.get("rejected_summaries", []), focus
        )
        episode = run_episode(llm, tools, task, config.run.steps_per_episode,
                              memory.transcript_path(round_number),
                              temperature=decision.temperature)
        gate = evaluate_gate(repo, before, git, config.gate, config.sandbox)
        bandit_reward = (
            1.0 if gate.verdict == "ACCEPTED"
            else -1.0 if gate.verdict == "REJECTED"
            else -0.1
        )
        update_action(bandit_state, decision, bandit_reward)
        state["bandit_state"] = bandit_state
        if gate.verdict == "ACCEPTED":
            sha = git.commit(f"round {round_number}: {focus[:50]}")
            state["plateau_streak"] = 0
        else:
            sha = git._run("rev-parse", "HEAD")
            if gate.verdict == "REJECTED":
                git.reset_clean()
                state["plateau_streak"] = int(state.get("plateau_streak", 0)) + 1
                state.setdefault("rejected_summaries", []).append(episode.summary[:150])
        record = {
            "round": round_number,
            "ts": datetime.now(timezone.utc).timestamp(),
            "focus": focus, "verdict": gate.verdict, "reasons": list(gate.reasons),
            "bandit_arm": decision.arm,
            "bandit_context": list(decision.context),
            "bandit_temperature": decision.temperature,
            "bandit_reward": bandit_reward,
            "before": before.to_dict(), "after": gate.after.to_dict(),
            **_episode_record(episode), "git_sha": sha,
        }
        memory.append(record)
        history.append(record)
        state["next_round"] = round_number + 1
        memory.write_state(state)
        recent = history[-config.run.plateau_rounds:] if config.run.plateau_rounds else []
        if recent and len(recent) >= config.run.plateau_rounds and all(
            item.get("verdict") != "ACCEPTED" for item in recent
        ):
            state["stop_reason"] = "plateau"
            memory.write_state(state)
            break
    return generate_report(run_dir)


def run_goals(goals: Iterable[tuple[str, str]], root: Path, llm: LLMClient,
              config: AppConfig) -> list[Path]:
    reports = []
    for name, goal in goals:
        reports.append(run_project(root / slugify(name), goal, config.model.model, llm, config))
    return reports
