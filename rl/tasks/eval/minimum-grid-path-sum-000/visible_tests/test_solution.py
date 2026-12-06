import pytest
from solution import solve

CASES = [([[[1, 3, 1], [1, 5, 1], [4, 2, 1]]], 7), ([[[6, 0, 7, 3], [8, 5, 5, 3]]], 19), ([[[9], [0], [5], [6]]], 20)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
