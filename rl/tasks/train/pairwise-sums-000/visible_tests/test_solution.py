import pytest
from solution import solve

CASES = [([[1, 2], [3, 4]], [4, 6]), ([[-6, 2, -1, -8, 0], [2, -1, -8, 5]], [-4, 1, -9, -3]), ([[6, 8, -8, -6, 7], [-2, 3, -1, -5]], [4, 11, -9, -11])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
