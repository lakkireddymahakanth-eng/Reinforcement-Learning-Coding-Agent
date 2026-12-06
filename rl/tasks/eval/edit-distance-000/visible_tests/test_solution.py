import pytest
from solution import solve

CASES = [(['kitten', 'sitting'], 3), (['aacbab', 'abcac'], 3), (['b', 'abaabc'], 5)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
