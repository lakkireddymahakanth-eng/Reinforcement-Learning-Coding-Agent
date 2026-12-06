import pytest
from solution import solve

CASES = [([[['a', 3], ['b', 1]]], 'aaab')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
