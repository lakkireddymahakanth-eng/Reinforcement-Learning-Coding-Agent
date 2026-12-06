import pytest
from solution import solve

CASES = [([[1, 2, 2, 3], 2], [1, 3]), ([[1, 1, 2, 4, 0, 3, 3, 2], 0], [1, 1, 2, 4, 3, 3, 2]), ([[4, 3, 1, 3, 3, 1], 1], [4, 3, 3, 3])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
