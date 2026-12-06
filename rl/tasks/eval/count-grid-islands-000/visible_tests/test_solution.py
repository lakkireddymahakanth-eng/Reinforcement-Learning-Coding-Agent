import pytest
from solution import solve

CASES = [([[[1, 1, 0], [0, 1, 0], [1, 0, 1]]], 3), ([[[1, 1, 0, 0, 1], [0, 0, 1, 0, 0]]], 3), ([[[0, 1, 0, 0, 0], [1, 1, 0, 0, 1], [0, 0, 1, 1, 1]]], 2)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
