import pytest
from solution import solve

CASES = [([['z', 'a', 'z', 'a'], 1], ['a']), ([['code', 'code', 'task', 'sky', 'green'], 3], ['code', 'green', 'sky']), ([['green', 'code', 'sky', 'task', 'blue', 'red', 'blue', 'red', 'task'], 2], ['blue', 'red']), ([['sky', 'green'], 2], ['green', 'sky']), ([['blue', 'blue', 'code', 'green', 'green', 'blue'], 3], ['blue', 'green', 'code']), ([['blue', 'task', 'task', 'code', 'task'], 3], ['task', 'blue', 'code']), ([['task', 'green', 'code', 'task'], 2], ['task', 'code']), ([['task', 'task', 'sky', 'sky', 'red', 'blue', 'red'], 3], ['red', 'sky', 'task']), ([['red', 'blue', 'blue', 'green', 'task', 'red', 'sky', 'blue', 'task', 'sky'], 1], ['blue']), ([['red', 'sky', 'task', 'green', 'green'], 1], ['green']), ([['task', 'red', 'code', 'red'], 2], ['red', 'code']), ([['task', 'code', 'red', 'code', 'green', 'red'], 2], ['code', 'red']), ([['task', 'code', 'sky', 'task'], 1], ['task'])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
