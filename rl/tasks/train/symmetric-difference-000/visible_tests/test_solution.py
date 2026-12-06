import pytest
from solution import solve

CASES = [([[1, 2, 3], [2, 4]], [1, 3, 4]), ([[5, 2, 6, 0, 7, 2, 3, 5], [0, 8, 1, 7, 7, 1, 2, 1, 5]], [1, 3, 6, 8]), ([[2, 6, 3, 4, 6, 8, 8, 6, 3, 8], [5, 3, 2, 1, 1, 5, 8, 8, 2]], [1, 4, 5, 6])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
