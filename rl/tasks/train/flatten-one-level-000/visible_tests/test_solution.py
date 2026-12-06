import pytest
from solution import solve

CASES = [([[[0, 1], [], [2]]], [0, 1, 2]), ([[[7, 1, 8], [4]]], [7, 1, 8, 4]), ([[[9, 1, 0]]], [9, 1, 0])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
