import json

from autodev.agent import run_episode
from autodev.gitops import GitOps
from autodev.memory import RunMemory


def test_agent_writes_file_and_finishes(workspace, tools, scripted_llm):
    llm = scripted_llm([
        json.dumps({"action": "write_file", "thought": "create", "path": "hello.py",
                    "content": "print('hello')\n"}),
        json.dumps({"action": "finish", "thought": "done", "summary": "Added hello"}),
    ])
    result = run_episode(llm, tools, "Build hello", 3)
    assert result.success and result.steps == 2
    assert (workspace / "hello.py").exists()


def test_agent_aborts_after_three_bad_replies(tools, scripted_llm):
    llm = scripted_llm(["not json"] * 3)
    result = run_episode(llm, tools, "task", 5)
    assert result.reason == "bad_format"
    assert llm.calls == 3


def test_git_init_commit_diff_and_reset(tmp_path):
    repo = tmp_path / "repo"
    git = GitOps(repo)
    git.initialize()
    (repo / "sample.txt").write_text("one")
    git.commit("baseline")
    (repo / "sample.txt").write_text("two")
    assert "sample.txt" in git.status()
    assert "two" in git.diff()
    git.reset_clean()
    assert (repo / "sample.txt").read_text() == "one"


def test_memory_state_is_atomic_and_log_round_trips(tmp_path):
    memory = RunMemory(tmp_path / "run")
    memory.write_state({"next_round": 3})
    memory.append({"round": 1})
    assert memory.read_state()["next_round"] == 3
    assert memory.history() == [{"round": 1}]
