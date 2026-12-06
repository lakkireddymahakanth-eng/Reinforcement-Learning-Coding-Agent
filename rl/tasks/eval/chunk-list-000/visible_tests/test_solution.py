import pytest
from solution import solve

CASES = [([[0], 2], [[0]]), ([[9, 4, 3, 5, 7, 9, 2, 2], 2], [[9, 4], [3, 5], [7, 9], [2, 2]]), ([[2, 1, 8, 1, 3], 4], [[2, 1, 8, 1], [3]])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
