from __future__ import annotations

import copy
import json
import random
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from rl.tasks.generators import GENERATORS
from rl.tasks.problem_bank import EVAL_PROBLEMS, TRAIN_PROBLEMS, Problem
from rl.tasks.quality import hidden_suite_problems

ROOT = Path(__file__).resolve().parent
CASES = list[tuple[list, object]]
EXTRA_VISIBLE_CASES = 2
GENERATED_HIDDEN_CASES = 12


@dataclass(frozen=True)
class TaskTemplate:
    name: str
    signature: str
    description: str
    reference: str
    make_cases: Callable[[int], CASES]


def _sum_positive(seed: int) -> CASES:
    rng = random.Random(seed)
    values = [rng.randint(-15, 20) for _ in range(12)]
    return [([values], sum(value for value in values if value > 0)), ([[]], 0)]


def _count_occurrences(seed: int) -> CASES:
    rng = random.Random(seed)
    target = rng.randint(-2, 4)
    values = [rng.randint(-3, 5) for _ in range(15)]
    return [([values, target], values.count(target)), ([[], target], 0)]


def _normalize_whitespace(seed: int) -> CASES:
    number = seed % 9 + 1
    text = ("  alpha " * number) + "\n beta\t gamma  "
    return [([text], " ".join(text.split())), ([" \t\n"], "")]


def _unique_preserve_order(seed: int) -> CASES:
    values = [seed % 4, "x", seed % 4, "y", "x"]
    return [([values], list(dict.fromkeys(values))), ([[]], [])]


def _rotate_left(seed: int) -> CASES:
    values = [seed, seed + 1, seed + 2, seed + 3]
    steps = seed % 11
    offset = steps % len(values)
    return [([values, steps], values[offset:] + values[:offset]), ([[], 4], [])]


def _flatten_one_level(seed: int) -> CASES:
    groups = [[seed, seed + 1], [], [seed + 2]]
    return [([groups], [seed, seed + 1, seed + 2]), ([[[]]], [])]


def _merge_sorted(seed: int) -> CASES:
    left = sorted([seed % 7, seed % 3, seed + 2])
    right = sorted([seed % 5, seed + 1, seed - 2])
    return [([left, right], sorted(left + right)), ([[], []], [])]


def _word_counts(seed: int) -> CASES:
    text = f"Blue sky blue task{seed % 5} SKY"
    expected: dict[str, int] = {}
    for word in text.lower().split():
        expected[word] = expected.get(word, 0) + 1
    return [([text], expected), ([""], {})]


def _top_k(seed: int) -> CASES:
    values = [seed % 13, -2, seed + 4, 8, 8, 0]
    k = seed % 5 + 1
    return [([values, k], sorted(values, reverse=True)[:k]), ([values, 0], [])]


def _todo_add(seed: int) -> CASES:
    items = [
        {"id": 1, "title": f"old-{seed}", "done": False},
        {"id": 2, "title": "done", "done": True},
    ]
    title = f"new-{seed}"
    expected = items + [{"id": 3, "title": title, "done": False}]
    first = [{"id": 1, "title": "first", "done": False}]
    return [([items, title], expected), ([[], "first"], first)]


def _expression(seed: int) -> CASES:
    a = seed % 9 + 1
    b = seed % 5 + 2
    return [
        ([f"({a} + {b}) * 2"], (a + b) * 2),
        ([f"{a} - {b} / 2"], a - b / 2),
    ]


def _balanced_brackets(seed: int) -> CASES:
    valid = "({[]})" if seed % 2 else "[({})]"
    return [([valid], True), (["([)]"], False), (["((("], False), ([""], True)]


def _binary_search(seed: int) -> CASES:
    values = sorted({seed - 3, seed, seed + 2, seed + 8})
    return [
        ([values, seed], values.index(seed)),
        ([values, seed + 1], -1),
        ([[], seed], -1),
    ]


def _chunk_list(seed: int) -> CASES:
    values = list(range(seed % 5 + 1))
    size = seed % 3 + 1
    chunks = [values[index:index + size] for index in range(0, len(values), size)]
    return [([values, size], chunks), ([[], size], [])]


def _run_length_encode(seed: int) -> CASES:
    text = ("a" * (seed % 4 + 1)) + "bb" + ("c" * 2)
    encoded: list[list[str | int]] = []
    for char in text:
        if encoded and encoded[-1][0] == char:
            encoded[-1][1] = int(encoded[-1][1]) + 1
        else:
            encoded.append([char, 1])
    return [([text], encoded), ([""], [])]


def _merge_intervals(seed: int) -> CASES:
    start = seed % 4
    intervals = [[start + 4, start + 7], [start, start + 2], [start + 1, start + 5]]
    return [([intervals], [[start, start + 7]]), ([[]], [])]


TRAIN_TEMPLATES: tuple[TaskTemplate, ...] = (
    TaskTemplate(
        "sum-positive",
        "solve(numbers)",
        "Return the sum of the positive integers in numbers; return zero when there are none.",
        "def solve(numbers):\n    return sum(value for value in numbers if value > 0)\n",
        _sum_positive,
    ),
    TaskTemplate(
        "normalize-whitespace",
        "solve(text)",
        "Collapse all whitespace runs in text to one ASCII space and trim the ends.",
        "def solve(text):\n    return ' '.join(text.split())\n",
        _normalize_whitespace,
    ),
    TaskTemplate(
        "unique-order",
        "solve(items)",
        "Return the items without duplicates, preserving each item's first occurrence.",
        "def solve(items):\n    return list(dict.fromkeys(items))\n",
        _unique_preserve_order,
    ),
    TaskTemplate(
        "rotate-left",
        "solve(items, steps)",
        "Rotate a list left by steps positions. Empty lists remain empty.",
        "def solve(items, steps):\n"
        "    if not items:\n        return []\n"
        "    offset = steps % len(items)\n"
        "    return items[offset:] + items[:offset]\n",
        _rotate_left,
    ),
    TaskTemplate(
        "flatten-one-level",
        "solve(groups)",
        "Flatten a list of lists by exactly one level while preserving order.",
        "def solve(groups):\n    return [item for group in groups for item in group]\n",
        _flatten_one_level,
    ),
    TaskTemplate(
        "merge-sorted",
        "solve(left, right)",
        "Merge two sorted integer lists into one sorted list, retaining duplicates.",
        "def solve(left, right):\n    return sorted(left + right)\n",
        _merge_sorted,
    ),
    TaskTemplate(
        "word-counts",
        "solve(text)",
        "Count whitespace-separated words case-insensitively and return a word-to-count dict.",
        "def solve(text):\n"
        "    counts = {}\n"
        "    for word in text.lower().split():\n"
        "        counts[word] = counts.get(word, 0) + 1\n"
        "    return counts\n",
        _word_counts,
    ),
    TaskTemplate(
        "top-k",
        "solve(numbers, k)",
        "Return the k largest integers in descending order; return an empty list when k <= 0.",
        "def solve(numbers, k):\n    return sorted(numbers, reverse=True)[:max(0, k)]\n",
        _top_k,
    ),
    TaskTemplate(
        "todo-add-from-goal",
        "solve(items, title)",
        "For a JSON todo list, append a new open item with the next integer id, "
        "title, and done=false.",
        "def solve(items, title):\n"
        "    return list(items) + [{'id': len(items) + 1, 'title': title, 'done': False}]\n",
        _todo_add,
    ),
    TaskTemplate(
        "expression-from-goal",
        "solve(expression)",
        "Evaluate a basic arithmetic expression containing integers, +, -, *, /, and parentheses. "
        "Do not use eval or execute arbitrary code.",
        """import ast
import operator

_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

def _calculate(node):
    if isinstance(node, ast.Expression):
        return _calculate(node.body)
    if isinstance(node, ast.Constant) and type(node.value) is int:
        return node.value
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_calculate(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_calculate(node.left), _calculate(node.right))
    raise ValueError("unsupported expression")

def solve(expression):
    return _calculate(ast.parse(expression, mode="eval"))
""",
        _expression,
    ),
)

EVAL_TEMPLATES: tuple[TaskTemplate, ...] = (
    TaskTemplate(
        "balanced-brackets",
        "solve(text)",
        "Return whether (), [], and {} are correctly balanced and properly nested.",
        """def solve(text):
    pairs = {')': '(', ']': '[', '}': '{'}
    stack = []
    for char in text:
        if char in '([{':
            stack.append(char)
        elif char in pairs:
            if not stack or stack.pop() != pairs[char]:
                return False
    return not stack
""",
        _balanced_brackets,
    ),
    TaskTemplate(
        "binary-search",
        "solve(numbers, target)",
        "Return the index of target in a sorted list, or -1 if absent. "
        "For duplicates return the first index.",
        """def solve(numbers, target):
    left, right = 0, len(numbers)
    while left < right:
        middle = (left + right) // 2
        if numbers[middle] < target:
            left = middle + 1
        else:
            right = middle
    return left if left < len(numbers) and numbers[left] == target else -1
""",
        _binary_search,
    ),
    TaskTemplate(
        "chunk-list",
        "solve(items, size)",
        "Split items into consecutive lists of at most size elements. size is always positive.",
        "def solve(items, size):\n"
        "    return [items[index:index + size] for index in range(0, len(items), size)]\n",
        _chunk_list,
    ),
    TaskTemplate(
        "run-length-encode",
        "solve(text)",
        "Encode adjacent equal characters as [character, count] pairs; empty text returns [].",
        """def solve(text):
    result = []
    for char in text:
        if result and result[-1][0] == char:
            result[-1][1] += 1
        else:
            result.append([char, 1])
    return result
""",
        _run_length_encode,
    ),
    TaskTemplate(
        "merge-intervals",
        "solve(intervals)",
        "Merge overlapping intervals and return them sorted by start. "
        "Intervals that touch overlap.",
        """def solve(intervals):
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged
""",
        _merge_intervals,
    ),
)


def _problem_template(problem: Problem) -> TaskTemplate:
    name, signature, description, reference, cases = problem

    def make_cases(_seed: int) -> CASES:
        return [(list(args), expected) for args, expected in cases]

    return TaskTemplate(
        name,
        signature,
        description,
        reference,
        make_cases,
    )


TRAIN_TEMPLATES = TRAIN_TEMPLATES + tuple(
    _problem_template(problem) for problem in TRAIN_PROBLEMS
)
EVAL_TEMPLATES = EVAL_TEMPLATES + tuple(
    _problem_template(problem) for problem in EVAL_PROBLEMS
)


def _render_tests(cases: CASES) -> str:
    return (
        "import pytest\n"
        "from solution import solve\n\n"
        f"CASES = {cases!r}\n\n"
        "@pytest.mark.parametrize(('args', 'expected'), CASES)\n"
        "def test_solve(args, expected):\n"
        "    assert solve(*args) == expected\n"
    )


def _reference_function(template: TaskTemplate) -> Callable[..., object]:
    namespace: dict[str, object] = {"__name__": f"reference_{template.name}"}
    exec(compile(template.reference, f"<reference {template.name}>", "exec"), namespace)
    solve = namespace["solve"]
    if not callable(solve):
        raise RuntimeError(f"Reference for {template.name} does not define solve().")
    return solve


def expand_cases(split: str, template: TaskTemplate, seed: int) -> tuple[CASES, CASES]:
    """Return (visible, hidden) cases: hand-written cases plus reference-checked fuzz cases."""
    base = template.make_cases(seed)
    generator = GENERATORS.get(template.name)
    if generator is None:
        raise RuntimeError(f"No input generator registered for {template.name}.")
    reference = _reference_function(template)
    rng = random.Random(f"{split}:{template.name}:{seed}")
    seen = {repr(args) for args, _ in base}
    wanted = EXTRA_VISIBLE_CASES + GENERATED_HIDDEN_CASES
    # Build a large pool, then pick round-robin across distinct outputs so no single
    # constant answer (e.g. always False / always -1) can pass most hidden cases.
    buckets: dict[str, CASES] = {}
    echo_cases: CASES = []
    pool_size = 0
    for _ in range(wanted * 80):
        if pool_size >= wanted * 6:
            break
        args = list(generator(rng))
        key = repr(args)
        if key in seen:
            continue
        seen.add(key)
        case = (args, reference(*copy.deepcopy(args)))
        pool_size += 1
        if args and case[0][0] == case[1]:
            echo_cases.append(case)  # input echoed back unchanged; keep these rare
        else:
            buckets.setdefault(repr(case[1]), []).append(case)
    order = list(buckets.values())
    rng.shuffle(order)
    generated: CASES = []
    while len(generated) < wanted and any(order):
        for bucket in order:
            if bucket and len(generated) < wanted:
                generated.append(bucket.pop(0))
    generated += echo_cases[: max(0, min(wanted - len(generated), wanted // 4))]
    visible = base[:1] + generated[:EXTRA_VISIBLE_CASES]
    hidden = base[1:] + generated[EXTRA_VISIBLE_CASES:]
    problems = hidden_suite_problems(hidden)
    if problems:
        raise RuntimeError(f"Weak hidden tests for {template.name}: {'; '.join(problems)}")
    return visible, hidden


def _build_task(split: str, template: TaskTemplate, variant: int) -> dict[str, str]:
    task_id = f"{template.name}-{variant:03d}"
    visible, hidden = expand_cases(split, template, variant + (1000 if split == "eval" else 0))
    example_args, example_expected = visible[0]
    prompt = (
        f"# Task: {task_id}\n\n{template.description}\n\n"
        f"Implement `{template.signature}` in `solution.py`.\n"
        "The visible tests are available in `visible_tests/`; hidden tests are run only "
        "after submission. Do not edit tests to change the score.\n\n"
        f"Example: `solve{tuple(example_args)}` returns `{example_expected!r}`.\n"
    )
    return {
        "task_id": task_id,
        "split": split,
        "problem_id": template.name,
        "prompt": prompt,
        "starter": (
            '"""Implement the task described in prompt.md."""\n\n'
            f"def solve({template.signature[len('solve('):-1]}):\n"
            "    raise NotImplementedError\n"
        ),
        "reference": template.reference,
        "visible_tests": _render_tests(visible),
        "hidden_tests": _render_tests(hidden),
    }


def _write_task(task: dict[str, str], base: Path) -> None:
    task_dir = base / task["task_id"]
    task_dir.mkdir(parents=True, exist_ok=True)
    (task_dir / "prompt.md").write_text(task["prompt"], encoding="utf-8")
    (task_dir / "metadata.json").write_text(
        json.dumps(
            {
                "task_id": task["task_id"],
                "split": task["split"],
                "problem_id": task["problem_id"],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    for folder in ("starter", "reference", "visible_tests", "hidden_tests"):
        (task_dir / folder).mkdir(exist_ok=True)
    (task_dir / "starter" / "solution.py").write_text(task["starter"], encoding="utf-8")
    (task_dir / "reference" / "solution.py").write_text(task["reference"], encoding="utf-8")
    (task_dir / "visible_tests" / "test_solution.py").write_text(
        task["visible_tests"], encoding="utf-8"
    )
    (task_dir / "hidden_tests" / "test_hidden.py").write_text(
        task["hidden_tests"], encoding="utf-8"
    )


def build_dataset(root: Path = ROOT) -> dict:
    root.mkdir(parents=True, exist_ok=True)
    train_dir, eval_dir = root / "train", root / "eval"
    for directory in (train_dir, eval_dir):
        directory.mkdir(parents=True, exist_ok=True)

    records = []
    for split, templates, destination in (
        ("train", TRAIN_TEMPLATES, train_dir),
        ("eval", EVAL_TEMPLATES, eval_dir),
    ):
        for template in templates:
            task = _build_task(split, template, 0)
            _write_task(task, destination)
            records.append(
                {
                    "task_id": task["task_id"],
                    "split": split,
                    "problem_id": template.name,
                }
            )
    train_problems = {row["problem_id"] for row in records if row["split"] == "train"}
    eval_problems = {row["problem_id"] for row in records if row["split"] == "eval"}
    if train_problems & eval_problems:
        raise RuntimeError("Train and evaluation problems must be disjoint.")
    if len(train_problems | eval_problems) < 100:
        raise RuntimeError("The dataset must contain at least 100 distinct problems.")

    manifest_path = root / "manifest.json"
    previous_records = []
    if manifest_path.exists():
        previous = json.loads(manifest_path.read_text(encoding="utf-8"))
        previous_records = previous.get("tasks", [])
    current_ids = {(row["split"], row["task_id"]) for row in records}
    for row in previous_records:
        split, task_id = row.get("split"), row.get("task_id")
        if split not in {"train", "eval"} or not isinstance(task_id, str):
            continue
        if (split, task_id) in current_ids:
            continue
        stale = (root / split / task_id).resolve()
        if stale.parent == (root / split).resolve() and stale.is_dir():
            shutil.rmtree(stale)

    manifest = {
        "schema_version": 3,
        "generated_from": "originally authored, distinct coding problems",
        "train_count": sum(row["split"] == "train" for row in records),
        "eval_count": sum(row["split"] == "eval" for row in records),
        "train_problem_ids": sorted(train_problems),
        "eval_problem_ids": sorted(eval_problems),
        "tasks": records,
    }
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return manifest


if __name__ == "__main__":
    result = build_dataset()
    print(
        f"Generated {result['train_count']} train and "
        f"{result['eval_count']} evaluation tasks in {ROOT}"
    )
