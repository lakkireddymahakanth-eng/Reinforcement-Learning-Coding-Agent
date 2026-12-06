import pytest
from solution import solve

CASES = [([4, 0], 1), ([10, 3], 120), ([16, 8], 12870), ([16, 4], 1820), ([8, 3], 56), ([15, 9], 5005), ([16, 10], 8008), ([8, 6], 28), ([13, 10], 286), ([13, 2], 78), ([17, 13], 2380), ([9, 7], 36), ([18, 12], 18564)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
