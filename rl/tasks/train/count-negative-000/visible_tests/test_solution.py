import pytest
from solution import solve

CASES = [([[-2, 0, 4, -1]], 2), ([[8, -7, 5, -9, 1, 4, -2, -8, 2]], 4), ([[8, -1]], 1)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
