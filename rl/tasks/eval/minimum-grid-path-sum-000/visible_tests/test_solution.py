import pytest
from solution import solve

CASES = [([[[1, 3, 1], [1, 5, 1], [4, 2, 1]]], 7)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
