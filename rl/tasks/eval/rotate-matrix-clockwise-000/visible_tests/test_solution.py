import pytest
from solution import solve

CASES = [([[[1, 2, 3], [4, 5, 6]]], [[4, 1], [5, 2], [6, 3]])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
