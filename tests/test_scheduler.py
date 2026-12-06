import json

from autodev.scheduler import ARMS, FOCI, build_context, choose_action, update_action


def test_context_uses_failure_coverage_round_and_verdict():
    context = build_context(
        [{"verdict": "REJECTED"}],
        failing_count=2,
        coverage=75,
        round_number=2,
        max_rounds=4,
    )
    assert context == (1.0, __import__("math").log1p(2), 0.75, 0.5, -1.0)


def test_linucb_selects_focus_temperature_and_persists_updates():
    history = []
    decision, state = choose_action(
        history,
        failing_count=0,
        coverage=None,
        round_number=1,
        max_rounds=4,
    )
    assert decision.focus == FOCI[0]
    assert decision.temperature == 0.1
    update_action(state, decision, 1.0)
    restored = json.loads(json.dumps(state))
    arm_state = restored["arms"][decision.arm]
    assert arm_state["pulls"] == 1
    assert arm_state["b"][0] == 1.0
    next_decision, _ = choose_action(
        history,
        failing_count=3,
        coverage=20,
        round_number=2,
        max_rounds=4,
        state=restored,
    )
    assert next_decision.arm in ARMS


def test_context_rejects_bad_coverage():
    try:
        build_context([], failing_count=0, coverage=120, round_number=1, max_rounds=1)
    except ValueError as exc:
        assert "coverage" in str(exc)
    else:
        raise AssertionError("invalid coverage was accepted")
