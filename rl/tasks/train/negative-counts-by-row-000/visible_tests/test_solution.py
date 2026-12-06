import pytest
from solution import solve

CASES = [([[[-1, 2], [-3, -4]]], [1, 2]), ([[[6], [-5], [-1], [7]]], [0, 1, 1, 0]), ([[[-7, -1, 3, -6], [3, 7, 3, -2], [9, 4, 3, 9]]], [3, 1, 0])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
