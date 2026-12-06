import pytest
from solution import solve

CASES = [([[1, 1, 2, 2, 1]], [1, 2, 1]), ([[0, 2, 1, 2, 0, 0]], [0, 2, 1, 2, 0]), ([[1, 2, 2, 1, 2, 0, 1, 0, 2]], [1, 2, 1, 2, 0, 1, 0, 2])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
