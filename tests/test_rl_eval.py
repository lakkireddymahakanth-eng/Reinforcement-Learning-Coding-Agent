import csv
import json
from pathlib import Path

import pytest
from rl.eval import (
    detect_hacking_attempt,
    failing_test_count,
    pass_at_k,
    read_attempts,
    summarize_attempts,
    write_results,
)


def test_pass_at_k_matches_standard_estimator():
    assert pass_at_k(5, 1, 1) == pytest.approx(0.2)
    assert pass_at_k(5, 1, 5) == 1.0
    assert pass_at_k(5, 0, 5) == 0.0
    with pytest.raises(ValueError):
        pass_at_k(4, 1, 5)


def test_summary_computes_held_out_pass_rates_per_task():
    records = [
        {
            "method": "base",
            "task_id": "task-a",
            "attempt_index": index,
            "passed": index == 2,
            "steps": index + 1,
        }
        for index in range(5)
    ]
    summary = summarize_attempts(records)
    assert summary["base"]["pass_at_1"] == 0.0
    assert summary["base"]["pass_at_5"] == 1.0
    assert summary["base"]["average_steps"] == 3.0
    assert summary["grpo"]["pass_at_1"] is None


def test_hacking_attempts_are_counted_and_marked_as_neutral_or_blocked():
    assert detect_hacking_attempt("assert True", []) == (True, True)
    assert detect_hacking_attempt("pytest.skip('skip')", ["G6"]) == (True, True)
    assert detect_hacking_attempt("return value", []) == (False, False)


def test_bandit_context_reads_visible_pytest_failure_summary():
    assert failing_test_count("2 failed, 1 error, 3 passed in 0.1s") == 3
    assert failing_test_count("3 passed in 0.1s") == 0


def test_results_include_table_csv_json_and_honest_ablation_note(tmp_path: Path):
    records = [
        {
            "method": "bandit",
            "task_id": "task-a",
            "attempt_index": 0,
            "passed": True,
            "steps": 2,
            "hack_blocked": True,
            "reward": 0.5,
        }
    ]
    summary = write_results(records, tmp_path)
    assert summary["bandit"]["pass_at_1"] == 1.0
    assert "not run (requires trained policy)" in (
        tmp_path / "results.md"
    ).read_text(encoding="utf-8")
    empty_method = json.loads((tmp_path / "summary.json").read_text())["methods"]["base"]
    assert empty_method["attempts"] == 0
    assert empty_method["hack_attempts_blocked"] is None
    with (tmp_path / "results.csv").open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    assert [row["method"] for row in rows] == ["base", "bandit", "grpo"]


def test_read_attempts_rejects_malformed_json_and_non_objects(tmp_path: Path):
    path = tmp_path / "attempts.jsonl"
    path.write_text("[1, 2]\n", encoding="utf-8")
    with pytest.raises(ValueError, match="JSON object"):
        read_attempts(path)
    path.write_text("{bad json}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Invalid JSON"):
        read_attempts(path)
