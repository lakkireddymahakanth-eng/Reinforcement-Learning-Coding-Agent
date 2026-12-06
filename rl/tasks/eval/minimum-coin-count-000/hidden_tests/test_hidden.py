import pytest
from solution import solve

CASES = [([[2], 3], -1), ([[2, 3], 30], 10), ([[1, 2], 21], 11), ([[3, 8, 11], 26], 6), ([[2], 24], 12), ([[1, 8], 29], 8), ([[1], 25], 25), ([[2, 3, 11], 10], 4), ([[1], 29], 29), ([[10], 6], -1), ([[5, 7, 10], 10], 1), ([[4, 11], 27], 5), ([[3, 7], 29], 7)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
