import pytest
from solution import solve

CASES = [([[1, 5, 2, 4], 2, 4], [2, 4]), ([[2, 1, -9, -6, -5, -8, 9], 1, 5], [2, 1]), ([[7, 5, 3, -1, -1, 6], -1, -1], [-1, -1])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
