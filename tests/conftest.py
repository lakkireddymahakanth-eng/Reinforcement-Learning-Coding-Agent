from __future__ import annotations

from pathlib import Path

import pytest

from autodev.config import AppConfig
from autodev.llm import ChatResult
from autodev.protocol import Action
from autodev.sandbox import RestrictedSandbox
from autodev.tools import ToolExecutor


class ScriptedLLM:
    def __init__(self, replies: list[str]):
        self.replies = list(replies)
        self.calls = 0

    def chat(self, messages, *, schema=None, temperature=None):
        if not self.replies:
            raise AssertionError("ScriptedLLM ran out of replies.")
        self.calls += 1
        return ChatResult(self.replies.pop(0), 3, 2, 0.01)


@pytest.fixture
def workspace(tmp_path: Path) -> Path:
    return tmp_path / "workspace"


@pytest.fixture
def tools(workspace: Path) -> ToolExecutor:
    workspace.mkdir()
    config = AppConfig()
    return ToolExecutor(workspace, RestrictedSandbox(workspace, config.sandbox))


@pytest.fixture
def action():
    return lambda name, **values: Action(name, {"action": name, **values})


@pytest.fixture
def scripted_llm():
    return ScriptedLLM
