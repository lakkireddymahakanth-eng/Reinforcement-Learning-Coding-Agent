import pytest
from solution import solve

CASES = [([[2, 7, 11, 15], 9], [0, 1]), ([[-14, -4, 17, 21, 6, -12, -9, -1], 38], [2, 3]), ([[-12, -16, 29, -4, -5, -19, 6], 2], [3, 6])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
