import pytest
from solution import solve

CASES = [(['abbcc'], [['a', 1], ['b', 2], ['c', 2]]), (['baaa'], [['b', 1], ['a', 3]]), (['baaaaaa'], [['b', 1], ['a', 6]])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
