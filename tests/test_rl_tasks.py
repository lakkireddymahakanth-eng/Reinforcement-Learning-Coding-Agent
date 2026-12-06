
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
