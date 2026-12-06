import pytest
from solution import solve

CASES = [([[1, 2, 3], 1], [3, 1, 2]), ([[11, 19, 10, 20, 13, 7], 2], [13, 7, 11, 19, 10, 20]), ([[0, 3], 11], [3, 0])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
