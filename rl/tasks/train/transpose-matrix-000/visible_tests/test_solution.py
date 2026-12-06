import pytest
from solution import solve

CASES = [([[[1, 2, 3], [4, 5, 6]]], [[1, 4], [2, 5], [3, 6]])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
