import json

from autodev.config import AppConfig, RunConfig, SandboxConfig
from autodev.orchestrator import run_project


def _reply(action, **values):
    return json.dumps({"action": action, "thought": "test action", **values})


def test_scripted_run_accepts_then_rejects_and_reports(tmp_path, scripted_llm):
    llm = scripted_llm([
        _reply("write_file", path="app.py", content="def answer():\n    return 42\n"),
        _reply("write_file", path="tests/test_app.py",
               content="from app import answer\n\ndef test_answer():\n    assert answer() == 42\n"),
        _reply("finish", summary="Built a tested app"),
        _reply("write_file", path="tests/test_extra.py",
               content="def test_extra():\n    assert 2 + 2 == 4\n"),
        _reply("finish", summary="Added passing coverage"),
        _reply("write_file", path="tests/test_bad.py",
               content="def test_bad():\n    assert False\n"),
        _reply("finish", summary="Tried a failing test"),
    ])
    defaults = AppConfig(sandbox=SandboxConfig(mode="restricted"))
    config = AppConfig(
        model=defaults.model,
        run=RunConfig(rounds=2, steps_per_episode=4, build_steps=4, plateau_rounds=5),
        sandbox=defaults.sandbox,
        gate=defaults.gate,
    )
    run_dir = tmp_path / "run"
    report = run_project(run_dir, "test goal", config.model.model, llm, config)
    records = [json.loads(line) for line in (run_dir / "log.jsonl").read_text().splitlines()]
    assert [record["verdict"] for record in records] == ["ACCEPTED", "REJECTED"]
    assert (run_dir / "repo" / "tests" / "test_extra.py").exists()
    assert not (run_dir / "repo" / "tests" / "test_bad.py").exists()
    assert report.exists()
    report_text = report.read_text()
    assert "Passed-test trajectory" in report_text
    assert "Top rejection reasons" in report_text


def test_zero_round_build_is_resumable(tmp_path, scripted_llm):
    llm = scripted_llm([
        _reply("write_file", path="README.md", content="# generated\n"),
        _reply("finish", summary="Built baseline"),
    ])
    config = AppConfig(sandbox=SandboxConfig(mode="restricted"))
    no_rounds = AppConfig(
        model=config.model,
        run=RunConfig(rounds=0, build_steps=3),
        sandbox=config.sandbox,
        gate=config.gate,
    )
    run_dir = tmp_path / "resume-run"
    run_project(run_dir, "a goal", config.model.model, llm, no_rounds)
    state = json.loads((run_dir / "state.json").read_text())
    assert state["built"] is True
    assert state["next_round"] == 1
    resume_config = AppConfig(
        model=config.model,
        run=RunConfig(rounds=1, steps_per_episode=2, build_steps=3, plateau_rounds=5),
        sandbox=config.sandbox,
        gate=config.gate,
    )
    resumed = scripted_llm([_reply("finish", summary="No changes needed")])
    run_project(run_dir, "a goal", config.model.model, resumed, resume_config)
    state = json.loads((run_dir / "state.json").read_text())
    assert state["next_round"] == 2
    assert resumed.calls == 1


def test_goal_queue_runs_each_project(tmp_path, scripted_llm):
    from autodev.orchestrator import run_goals

    llm = scripted_llm([
        _reply("write_file", path="README.md", content="# first\n"),
        _reply("finish", summary="first"),
        _reply("write_file", path="README.md", content="# second\n"),
        _reply("finish", summary="second"),
    ])
    config = AppConfig(sandbox=SandboxConfig(mode="restricted"))
    no_rounds = AppConfig(
        model=config.model,
        run=RunConfig(rounds=0, build_steps=3),
        sandbox=config.sandbox,
        gate=config.gate,
    )
    reports = run_goals([("one", "first goal"), ("two", "second goal")],
                        tmp_path, llm, no_rounds)
    assert [path.parent.name for path in reports] == ["one", "two"]
