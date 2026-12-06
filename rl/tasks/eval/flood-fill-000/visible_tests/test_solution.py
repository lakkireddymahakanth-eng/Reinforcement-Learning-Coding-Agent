import pytest
from solution import solve

CASES = [([[[1, 1, 0], [1, 0, 0]], 0, 0, 2], [[2, 2, 0], [2, 0, 0]]), ([[[1, 1, 0, 1], [1, 2, 1, 1], [2, 2, 1, 1]], 0, 0, 3], [[3, 3, 0, 1], [3, 2, 1, 1], [2, 2, 1, 1]]), ([[[0, 0, 2, 0], [1, 1, 2, 0]], 0, 2, 3], [[0, 0, 3, 0], [1, 1, 3, 0]])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
