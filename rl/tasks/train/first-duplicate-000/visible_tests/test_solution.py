import pytest
from solution import solve

CASES = [([[3, 1, 3, 1]], 3), ([[5, 7, 5, 8, 6, 1]], 5), ([[5, 1, 1, 6]], 1)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
