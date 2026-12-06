import pytest
from solution import solve

CASES = [([['a', 'b', 'c', 'd'], 2], ['a', 'c'])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
