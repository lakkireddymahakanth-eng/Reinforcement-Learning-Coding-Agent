import pytest
from solution import solve

CASES = [([[-2, 1, -3, 4, -1, 2, 1, -5]], 6), ([[-1, 3, 5, 9, 1, 0, -3, 2, 5]], 22), ([[6]], 6)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
