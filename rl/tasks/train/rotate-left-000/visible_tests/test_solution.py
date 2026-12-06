import pytest
from solution import solve

CASES = [([[0, 1, 2, 3], 0], [0, 1, 2, 3]), ([[20, 15, 14, 19, 9, 3], 5], [3, 20, 15, 14, 19, 9]), ([[8, 20, 9, 19, 20], 2], [9, 19, 20, 8, 20])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
