import pytest
from solution import solve

CASES = [([[3, 1, 2], [2, 4, 1]], [1, 2]), ([[5, 0, 6, 2, 8, 8, 6, 5], [7, 1, 3, 5, 5, 4]], [5]), ([[4, 5, 2, 1], [2, 5, 4, 0]], [2, 4, 5])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
