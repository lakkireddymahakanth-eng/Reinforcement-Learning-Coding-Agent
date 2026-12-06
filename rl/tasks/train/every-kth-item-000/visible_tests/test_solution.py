import pytest
from solution import solve

CASES = [([['a', 'b', 'c', 'd'], 2], ['a', 'c']), ([['c', 'a', 'c', 'b'], 4], ['c']), ([['d', 'f', 'd', 'b', 'e', 'd', 'e', 'a'], 3], ['d', 'b', 'e'])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
