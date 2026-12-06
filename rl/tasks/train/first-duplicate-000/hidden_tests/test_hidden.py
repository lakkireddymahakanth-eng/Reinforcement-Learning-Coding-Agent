import pytest
from solution import solve

CASES = [([[1, 2, 3]], None), ([[0, 3, 8, 5, 0, 4]], 0), ([[5, 8, 4, 2, 8, 4, 8]], 8), ([[2, 2, 0]], 2), ([[7, 6, 4, 4, 1, 1]], 4), ([[6, 6, 2, 8, 3, 0, 5]], 6), ([[7]], None), ([[8, 0, 7, 3, 7, 5, 7]], 7), ([[3, 3]], 3), ([[1, 0, 5, 5]], 5), ([[1, 1]], 1), ([[8, 0, 0, 0, 8, 4]], 0), ([[8, 6, 2, 4, 8]], 8)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
