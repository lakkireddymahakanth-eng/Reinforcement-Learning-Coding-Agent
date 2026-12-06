from pathlib import Path

import pytest
from rl.testing import run_hidden_tests


class FakeSandbox:
    def __init__(self, output: str):
        self.output = output

    def run(self, command: str) -> str:
        raise AssertionError("Hidden evaluator must use the dedicated method.")

    def run_hidden_tests(self, hidden_tests: Path) -> str:
        return self.output


def test_hidden_pass_rate_counts_skips_as_nonpassing(tmp_path: Path):
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    hidden = tmp_path / "hidden"
    hidden.mkdir()
    result = run_hidden_tests(
        workspace,
        hidden,
        FakeSandbox("3 passed, 1 failed, 1 skipped\n[exit code: 1]"),
    )
    assert result.passed == 3
    assert result.total == 5
    assert result.pass_rate == pytest.approx(0.6)


def test_hidden_test_path_is_redacted(tmp_path: Path):
    hidden = tmp_path / "private"
    hidden.mkdir()
    result = run_hidden_tests(
        tmp_path,
        hidden,
        FakeSandbox(f"error in {hidden}\n[exit code: 2]"),
    )
    assert str(hidden) not in result.output
    assert "<hidden-tests>" in result.output


def test_missing_hidden_tests_are_an_error(tmp_path: Path):
    with pytest.raises(FileNotFoundError, match="does not exist"):
        run_hidden_tests(tmp_path, tmp_path / "missing", FakeSandbox(""))
