import pytest
from solution import solve

CASES = [([[[4, 7], [0, 2], [1, 5]]], [[0, 7]])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
