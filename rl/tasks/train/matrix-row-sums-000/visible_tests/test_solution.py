import pytest
from solution import solve

CASES = [([[[1, 2], [3, 4]]], [3, 7]), ([[[6, -8, -3, -9], [-8, -9, -2, 7]]], [-14, -12]), ([[[-5, -7], [9, 0]]], [-12, 9])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
