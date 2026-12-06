import pytest
from solution import solve

CASES = [([1, 1], 1), ([4, 5], 35), ([8, 4], 120), ([5, 5], 70), ([2, 8], 8), ([2, 4], 4), ([8, 3], 36), ([2, 3], 3), ([6, 6], 252), ([7, 6], 462), ([7, 4], 84), ([6, 4], 56), ([8, 6], 792)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
