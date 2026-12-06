import pytest
from solution import solve

CASES = [(['abbcc'], [['a', 1], ['b', 2], ['c', 2]])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
