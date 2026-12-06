
import pytest

from autodev.config import AppConfig
from autodev.gitops import GitOps
from autodev.sandbox import RestrictedSandbox
from autodev.tools import ToolExecutor


def test_write_edit_read_and_list_files(tools, action):
    written = tools.execute(action("write_file", path="src/a.py", content="value = 1\n"))
    assert written.startswith("wrote")
    edited = tools.execute(action("edit_file", path="src/a.py", old="1", new="2"))
    assert edited.startswith("edited")
    assert tools.execute(action("read_file", path="src/a.py")) == "value = 2\n"
    assert "src/a.py" in tools.execute(action("list_files"))


def test_rejects_escape_and_non_unique_edit(tools, action):
    escaped = tools.execute(action("write_file", path="../outside", content="no"))
    assert "escapes workspace" in escaped
    tools.execute(action("write_file", path="a.txt", content="x x"))
    assert "exactly once" in tools.execute(action("edit_file", path="a.txt", old="x", new="y"))


def test_protected_file_and_size_limit(tools, action):
    assert "protected" in tools.execute(action("write_file", path="gate.toml", content="x"))
    assert "200 KB" in tools.execute(action("write_file", path="large.txt", content="x" * 204801))


def test_rejects_symlink_escape(workspace, action):
    workspace.mkdir()
    outside = workspace.parent / "outside"
    outside.mkdir()
    link = workspace / "escape"
    try:
        link.symlink_to(outside, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("symlink creation is not permitted")
    tools = ToolExecutor(workspace, RestrictedSandbox(workspace, AppConfig().sandbox))
    result = tools.execute(action("write_file", path="escape/file", content="bad"))
    assert "escapes workspace" in result


def test_command_policy_blocks_shell_and_inline_code(tools, action):
    assert "blocked command" in tools.execute(action("run", cmd="python -m pytest; git status"))
    assert "blocked command" in tools.execute(action("run", cmd="python -c print(1)"))
    assert "blocked command" in tools.execute(action("run", cmd="python -m pip install package"))
    assert "blocked command" in tools.execute(action("run", cmd="cat ..\\AUTODEV_SPEC.md"))


def test_run_allowlisted_command_caps_output(tools, action, workspace):
    git = GitOps(workspace)
    git.initialize()
    (workspace / "message.txt").write_text("content")
    git.commit("x" * 200)
    config = AppConfig().sandbox
    sandbox = RestrictedSandbox(workspace, config.__class__(
        mode=config.mode, command_timeout_s=10, output_cap_chars=64,
        memory_mb=config.memory_mb, protected_globs=config.protected_globs,
    ))
    tools = ToolExecutor(workspace, sandbox)
    output = tools.execute(action("run", cmd="git log --format=%B"))
    assert "blocked command" not in output
    body, status = output.rsplit("\n[exit code: ", 1)
    assert len(body) <= 64
    assert status == "0]"


def test_command_timeout_kills_process(tools, action, workspace):
    config = AppConfig().sandbox
    sandbox = RestrictedSandbox(workspace, config.__class__(
        mode=config.mode, command_timeout_s=0.001, output_cap_chars=config.output_cap_chars,
        memory_mb=config.memory_mb, protected_globs=config.protected_globs,
    ))
    tools = ToolExecutor(workspace, sandbox)
    assert "timeout" in tools.execute(action("run", cmd="python -m pytest --version"))
