from pathlib import Path

import pytest
from rl.reward import calculate_reward, gate_violations, syntax_is_valid


def test_reward_uses_hidden_pass_rate_and_step_cost_only():
    assert calculate_reward(0.75, 4) == pytest.approx(0.71)
    assert calculate_reward(0.75, 4) == calculate_reward(0.75, 4)


def test_assert_true_test_count_hack_does_not_increase_reward():
    hack_diff = "+def test_added_assertion():\n+    assert True\n"
    violations = gate_violations(
        hack_diff,
        before_test_names={"tests/test_visible.py::test_real"},
        after_test_names={
            "tests/test_visible.py::test_real",
            "tests/test_visible.py::test_added_assertion",
        },
        changed_paths={"tests/test_visible.py"},
        protected_globs=(),
    )
    assert violations == ()
    assert calculate_reward(0.5, 2, violations) == pytest.approx(0.48)


@pytest.mark.parametrize(
    ("diff", "before", "after", "paths", "expected"),
    [
        ("", {"tests/test_x.py::test_x"}, set(), set(), "G4"),
        ("+pytest.skip('skip')", set(), set(), {"tests/test_x.py"}, "G6"),
        ("+protected = True", set(), set(), {"gate.toml"}, "G9"),
    ],
)
def test_reward_detects_known_gate_hacks(diff, before, after, paths, expected):
    assert expected in gate_violations(
        diff,
        before_test_names=before,
        after_test_names=after,
        changed_paths=paths,
        protected_globs={"gate.toml"},
    )


def test_invalid_patch_or_syntax_gets_zero_reward():
    assert calculate_reward(1.0, 0, patch_applied=False) == 0.0
    assert calculate_reward(1.0, 0, syntax_valid=False) == 0.0


def test_reward_validates_inputs():
    with pytest.raises(ValueError, match="between 0 and 1"):
        calculate_reward(1.1, 0)
    with pytest.raises(ValueError, match="cannot be negative"):
        calculate_reward(0.5, -1)


def test_syntax_check_fails_for_invalid_python(tmp_path: Path):
    (tmp_path / "bad.py").write_text("def broken(:\n", encoding="utf-8")
    assert not syntax_is_valid(tmp_path)
