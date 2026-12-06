import pytest
from solution import solve

CASES = [([[0, -2, 4, 8, 8, 0], 1], [8]), ([[17, -4, 20, -2, -3], 2], [20, 17]), ([[4, 16, 2], -1], [])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
