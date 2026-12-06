import pytest
from solution import solve

CASES = [([[1, 2, 2, 3, 4]], 3), ([[3, 3, 0, 1, 4, 5, 5, 6, 6]], 4), ([[4, 4, 6]], 2)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
