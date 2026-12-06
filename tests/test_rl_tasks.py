
import json

from rl.tasks.build_dataset import ROOT
from rl.tasks.validate_dataset import validate_dataset


def test_generated_dataset_has_100_distinct_problem_disjoint_splits():
    training, evaluation = validate_dataset(ROOT)
    assert training == 70
    assert evaluation == 30
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    assert len(manifest["train_problem_ids"]) == training
    assert len(manifest["eval_problem_ids"]) == evaluation
    assert not set(manifest["train_problem_ids"]) & set(manifest["eval_problem_ids"])
    assert len({record["problem_id"] for record in manifest["tasks"]}) == 100
    assert (ROOT / "manifest.json").is_file()
    assert list((ROOT / "train").glob("*/hidden_tests/test_hidden.py"))
    assert list((ROOT / "eval").glob("*/visible_tests/test_solution.py"))


def test_trivial_solutions_cannot_pass_most_hidden_tests():
    """Reward-hacking guard: constant or echo answers must fail most hidden cases."""
    import json

    from rl.tasks.quality import MIN_HIDDEN_CASES, trivial_pass_rates
    from rl.tasks.validate_dataset import _cases

    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    for record in manifest["tasks"]:
        path = ROOT / record["split"] / record["task_id"] / "hidden_tests" / "test_hidden.py"
        cases = _cases(path)
        assert len(cases) >= MIN_HIDDEN_CASES, record["task_id"]
        for name, rate in trivial_pass_rates(cases).items():
            assert round(rate * len(cases)) <= -(-len(cases) // 2), (record["task_id"], name)


def test_weak_suite_is_rejected():
    from rl.tasks.quality import hidden_suite_problems

    assert hidden_suite_problems([(([],), 0)])  # the old count-even hidden suite
    assert hidden_suite_problems([((i,), True) for i in range(10)])
