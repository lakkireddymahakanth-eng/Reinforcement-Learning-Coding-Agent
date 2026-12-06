import pytest
from solution import solve

CASES = [([[1, 2, 3, 1]], 2), ([[13, 58, 99, 78, 75, 73]], 2), ([[4, 11, 25, 34, 43, 73, 57, 51]], 5)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
