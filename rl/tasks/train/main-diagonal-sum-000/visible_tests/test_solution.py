import pytest
from solution import solve

CASES = [([[[1, 2], [3, 4]]], 5), ([[[9, 4, -7, 1], [-8, 6, 9, -1], [-2, 6, -1, -7], [-2, -3, 8, 4]]], 18), ([[[9, 6, 4], [-4, -6, 0], [-4, 0, -7]]], -4)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
