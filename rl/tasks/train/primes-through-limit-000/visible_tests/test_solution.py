import pytest
from solution import solve

CASES = [([10], [2, 3, 5, 7]), ([59], [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59]), ([35], [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
