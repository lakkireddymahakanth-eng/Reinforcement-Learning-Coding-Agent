import pytest
from solution import solve

CASES = [([['i', 'love', 'i', 'code', 'love', 'i'], 2], ['i', 'love']), ([['blue', 'red', 'green', 'green', 'blue', 'code'], 2], ['blue', 'green']), ([['code', 'sky', 'task', 'blue', 'green', 'code', 'task', 'blue', 'green'], 2], ['blue', 'code'])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
