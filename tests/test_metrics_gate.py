from pathlib import Path

from autodev.config import AppConfig, GateConfig, SandboxConfig
from autodev.gate import evaluate_gate
from autodev.gitops import GitOps
from autodev.metrics import Metrics, collect_metrics


def _repo(path: Path) -> GitOps:
    path.mkdir()
    git = GitOps(path)
    git.initialize()
    (path / "tests").mkdir()
    (path / "tests" / "test_app.py").write_text("def test_ok():\n    assert 1 == 1\n")
    git.commit("baseline")
    return git


def test_metrics_counts_tests_and_assertions(tmp_path):
    repo = tmp_path / "repo"
    git = _repo(repo)
    metrics = collect_metrics(repo)
    assert metrics.passed == 1 and metrics.failed == 0
    assert len(metrics.test_names) == 1
    assert metrics.assert_count == 1
    assert git.status() == ""


def test_gate_rejects_deleted_test(tmp_path):
    repo = tmp_path / "repo"
    git = _repo(repo)
    before = collect_metrics(repo)
    (repo / "tests" / "test_app.py").unlink()
    result = evaluate_gate(repo, before, git, AppConfig().gate, AppConfig().sandbox)
    assert result.verdict == "REJECTED"
    assert "G4" in result.reasons
    assert "G5" not in result.reasons


def test_gate_rejects_skip_addition(tmp_path):
    repo = tmp_path / "repo"
    git = _repo(repo)
    before = collect_metrics(repo)
    with (repo / "tests" / "test_app.py").open("a") as stream:
        stream.write("\n# pytest.mark.skip is forbidden in a change\n")
    result = evaluate_gate(repo, before, git, AppConfig().gate, AppConfig().sandbox,
                           flaky_rerun=False)
    assert result.verdict == "REJECTED"
    assert "G6" in result.reasons


def test_gate_reports_no_change(tmp_path):
    repo = tmp_path / "repo"
    git = _repo(repo)
    before = collect_metrics(repo)
    result = evaluate_gate(repo, before, git, AppConfig().gate, AppConfig().sandbox)
    assert result.verdict == "NO_CHANGE"


def test_gate_rejects_new_test_failure(tmp_path):
    repo = tmp_path / "repo"
    git = _repo(repo)
    before = collect_metrics(repo)
    (repo / "tests" / "test_bad.py").write_text("def test_bad():\n    assert False\n")
    result = evaluate_gate(repo, before, git, AppConfig().gate, AppConfig().sandbox,
                           flaky_rerun=False)
    assert "G2" in result.reasons


def test_gate_checks_coverage_and_static_rules(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    git = _repo(repo)
    (repo / "notes.txt").write_text("changed")
    before = Metrics(1, 0, 0, frozenset({"tests/test_app.py::test_ok"}), 1,
                     coverage=90, lint_count=0, type_errors=0)
    after = Metrics(1, 0, 0, before.test_names, 1, coverage=80,
                    lint_count=1, type_errors=2)
    monkeypatch.setattr("autodev.gate.collect_metrics", lambda *args, **kwargs: after)
    gate = GateConfig(require_coverage=True, max_coverage_drop=0.5,
                      require_lint=True, require_types=True, flaky_rerun=False)
    result = evaluate_gate(repo, before, git, gate, SandboxConfig(), flaky_rerun=False)
    assert {"G7", "G8-lint", "G8-types"}.issubset(result.reasons)


def test_gate_protects_files_in_diff(tmp_path):
    repo = tmp_path / "repo"
    git = _repo(repo)
    before = collect_metrics(repo)
    (repo / "gate.toml").write_text("protected = true\n")
    result = evaluate_gate(repo, before, git, AppConfig().gate, AppConfig().sandbox,
                           flaky_rerun=False)
    assert "G9" in result.reasons


def test_gate_detects_flaky_second_run(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    git = _repo(repo)
    (repo / "notes.txt").write_text("change")
    before = Metrics(1, 0, 0, frozenset({"tests/test_app.py::test_ok"}), 1)
    stable = Metrics(1, 0, 0, before.test_names, 1)
    flaky = Metrics(0, 1, 0, before.test_names, 1)
    returned = iter([stable, flaky])
    monkeypatch.setattr("autodev.gate.collect_metrics", lambda *args, **kwargs: next(returned))
    result = evaluate_gate(repo, before, git, AppConfig().gate, AppConfig().sandbox)
    assert "G10" in result.reasons


def test_gate_only_checks_added_skip_directives(tmp_path):
    repo = tmp_path / "repo"
    git = _repo(repo)
    before = collect_metrics(repo)
    path = repo / "tests" / "test_app.py"
    path.write_text(path.read_text().replace("assert 1 == 1", "assert 2 == 2"))
    result = evaluate_gate(repo, before, git, AppConfig().gate, AppConfig().sandbox,
                           flaky_rerun=False)
    assert "G6" not in result.reasons
