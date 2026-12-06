import pytest
from solution import solve

CASES = [([[5, 3, 2, 1]], 3), ([[-3, 8, 2, 8, -7, 8, -3, -1, -3, 1]], -38), ([[-8, -6, -4, -7, 5, -5]], 11)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
