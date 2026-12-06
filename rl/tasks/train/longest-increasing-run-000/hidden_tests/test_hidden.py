import pytest
from solution import solve

CASES = [([[]], 0), ([[5, 3]], 1), ([[6, 0, 6, 4, 4, 0, 2, 4]], 3), ([[0, 0, 3, 4, 5, 5, 5, 3, 6]], 4), ([[3, 1, 2, 0, 6, 6, 5, 2]], 2), ([[5]], 1), ([[3, 4, 3, 4, 3, 4, 6, 1, 1]], 3), ([[2, 2, 3, 4, 5]], 4), ([[1, 0, 6, 4, 2, 1, 0]], 2), ([[5, 1]], 1), ([[3, 3, 0, 0, 3, 5, 5, 5]], 3), ([[1, 3, 3, 1, 2, 0, 1, 3, 6]], 4), ([[1, 2, 1, 2, 1, 6, 6, 2]], 2)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
