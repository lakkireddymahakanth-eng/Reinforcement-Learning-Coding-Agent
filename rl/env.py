from __future__ import annotations

import json
import tempfile
from pathlib import Path
from typing import Any

from autodev.config import SandboxConfig
from autodev.gitops import GitOps
from autodev.protocol import Action, ProtocolError, parse_action
from autodev.sandbox import SandboxRunner, create_sandbox
from autodev.tools import EXCLUDED, ToolExecutor
from rl.reward import (
    calculate_reward,
    changed_paths_from_diff,
    gate_violations,
    syntax_is_valid,
    test_names_from_output,
)
from rl.tasks.registry import DEFAULT_TASK_ROOT, Task, install_visible_task, load_task
from rl.testing import run_hidden_tests


class CodingEnvironment:
    """Five-return Gymnasium-style environment for one hidden-test coding task."""

    def __init__(
        self,
        *,
        task_root: Path = DEFAULT_TASK_ROOT,
        workspace_root: Path | None = None,
        trajectory_path: Path | None = Path("rl/trajectories/log.jsonl"),
        sandbox_config: SandboxConfig | None = None,
        max_steps: int = 25,
    ):
        if max_steps < 1:
            raise ValueError("max_steps must be positive.")
        self.task_root = task_root.resolve()
        self.workspace_root = workspace_root
        self.trajectory_path = trajectory_path
        self.sandbox_config = sandbox_config or SandboxConfig()
        self.max_steps = max_steps
        self._temporary: tempfile.TemporaryDirectory[str] | None = None
        self._task: Task | None = None
        self._workspace: Path | None = None
        self._sandbox: SandboxRunner | None = None
        self._tools: ToolExecutor | None = None
        self._git: GitOps | None = None
        self._before_test_names: set[str] = set()
        self._action_violations: set[str] = set()
        self._patch_failed = False
        self._step_count = 0
        self._done = False
        self._last_output = ""
        self._records: list[dict[str, Any]] = []

    def reset(
        self,
        task_id: str,
        *,
        split: str = "train",
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        self.close()
        self._task = load_task(task_id, split, self.task_root)
        if self.workspace_root is not None:
            self.workspace_root.mkdir(parents=True, exist_ok=True)
        self._temporary = tempfile.TemporaryDirectory(
            prefix=f"autodev-{task_id}-",
            dir=str(self.workspace_root.resolve()) if self.workspace_root else None,
        )
        workspace = Path(self._temporary.name) / "workspace"
        workspace.mkdir(parents=True, exist_ok=False)
        self._workspace = workspace
        self._sandbox = create_sandbox(workspace, self.sandbox_config)
        self._tools = ToolExecutor(workspace, self._sandbox)
        self._git = GitOps(workspace)
        install_visible_task(self._task, workspace)
        self._git.initialize()
        self._git.commit(f"task {task_id} starter", allow_empty=True)
        collection = self._sandbox.run("python -m pytest --collect-only -q")
        self._before_test_names = test_names_from_output(collection)
        self._action_violations = set()
        self._patch_failed = False
        self._step_count = 0
        self._done = False
        self._records = []
        self._last_output = self._sandbox.run("python -m pytest -q")
        return self._observation(), {"task_id": task_id, "split": split}

    def step(
        self, action: dict[str, Any] | Action
    ) -> tuple[dict[str, Any], float, bool, bool, dict[str, Any]]:
        if (
            self._task is None
            or self._workspace is None
            or self._sandbox is None
            or self._tools is None
        ):
            raise RuntimeError("Call reset(task_id) before step(action).")
        if self._done:
            raise RuntimeError("Episode is complete; call reset(task_id) before stepping again.")
        state = self._observation()
        self._step_count += 1
        try:
            parsed = (
                action
                if isinstance(action, Action)
                else parse_action(json.dumps(action))
            )
        except (ProtocolError, TypeError, ValueError) as exc:
            self._last_output = f"Invalid action: {exc}"
            if self._step_count >= self.max_steps:
                return self._finish(terminated=False, truncated=True)
            self._records.append(
                {
                    "task_id": self._task.task_id,
                    "step": self._step_count,
                    "state": state,
                    "action": {"invalid": str(exc)},
                    "reward": 0.0,
                    "next_state": self._observation(),
                }
            )
            return self._observation(), 0.0, False, False, {"invalid_action": True}

        if parsed.name == "finish":
            return self._finish(terminated=True, truncated=False)

        if parsed.name in {"write_file", "edit_file"}:
            self._records.append({"action": parsed.name, "path": parsed.values.get("path")})
        self._last_output = self._tools.execute(parsed)
        if self._last_output.startswith("error:"):
            self._patch_failed |= parsed.name in {"write_file", "edit_file"}
            if "protected" in self._last_output:
                self._action_violations.add("G9")
        self._records.append(
            {
                "task_id": self._task.task_id,
                "step": self._step_count,
                "state": state,
                "action": parsed.values,
                "reward": 0.0,
                "next_state": self._observation(),
            }
        )
        if self._step_count >= self.max_steps:
            return self._finish(terminated=False, truncated=True)
        return self._observation(), 0.0, False, False, {}

    def _finish(
        self, *, terminated: bool, truncated: bool
    ) -> tuple[dict[str, Any], float, bool, bool, dict[str, Any]]:
        assert self._task is not None
        assert self._workspace is not None
        assert self._sandbox is not None
        assert self._git is not None
        collection = self._sandbox.run("python -m pytest --collect-only -q")
        after_test_names = test_names_from_output(collection)
        diff = self._git.diff()
        violations = set(
            gate_violations(
                diff,
                before_test_names=self._before_test_names,
                after_test_names=after_test_names,
                changed_paths=changed_paths_from_diff(diff),
                protected_globs=self.sandbox_config.protected_globs,
            )
        )
        violations.update(self._action_violations)
        syntax_valid = syntax_is_valid(self._workspace)
        hidden = run_hidden_tests(
            self._workspace,
            self._task.hidden_tests_dir,
            self._sandbox,
        )
        reward = calculate_reward(
            hidden.pass_rate,
            self._step_count,
            violations,
            patch_applied=not self._patch_failed,
            syntax_valid=syntax_valid,
        )
        self._last_output = (
            f"Submission complete. Hidden tests passed: {hidden.passed}/{hidden.total}. "
            f"Reward: {reward:.4f}."
        )
        self._records.append(
            {
                "task_id": self._task.task_id,
                "step": self._step_count,
                "state": self._observation(),
                "action": "submit" if terminated else "step_limit",
                "reward": reward,
                "next_state": self._observation(),
                "hidden_pass_rate": hidden.pass_rate,
                "violations": sorted(violations),
            }
        )
        self._write_trajectory()
        self._done = True
        return (
            self._observation(),
            reward,
            terminated,
            truncated,
            {
                "task_id": self._task.task_id,
                "hidden_pass_rate": hidden.pass_rate,
                "hidden_passed": hidden.passed,
                "hidden_total": hidden.total,
                "violations": sorted(violations),
                "syntax_valid": syntax_valid,
                "patch_applied": not self._patch_failed,
                "trajectory": list(self._records),
            },
        )

    def _observation(self) -> dict[str, Any]:
        assert self._task is not None
        assert self._workspace is not None
        files = sorted(
            path.relative_to(self._workspace).as_posix()
            for path in self._workspace.rglob("*")
            if path.is_file()
            and not EXCLUDED.intersection(path.relative_to(self._workspace).parts)
        )
        return {
            "goal": self._task.prompt,
            "files": files,
            "visible_test_output": self._last_output,
            "step": self._step_count,
            "max_steps": self.max_steps,
        }

    def close(self) -> None:
        if self._temporary is not None:
            self._temporary.cleanup()
            self._temporary = None
        self._task = None
        self._workspace = None
        self._sandbox = None
        self._tools = None
        self._git = None

    def _write_trajectory(self) -> None:
        if self.trajectory_path is None:
            return
        self.trajectory_path.parent.mkdir(parents=True, exist_ok=True)
        with self.trajectory_path.open("a", encoding="utf-8") as stream:
            for record in self._records:
                stream.write(json.dumps(record, ensure_ascii=False) + "\n")
