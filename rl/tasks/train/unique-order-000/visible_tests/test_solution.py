import pytest
from solution import solve

CASES = [([[0, 'x', 0, 'y', 'x']], [0, 'x', 'y']), ([[1, 1, 0, 1]], [1, 0]), ([[0, 2, 'x', 'x', 'y', 2]], [0, 2, 'x', 'y'])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
