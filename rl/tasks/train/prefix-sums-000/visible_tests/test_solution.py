import pytest
from solution import solve

CASES = [([[1, 2, 3]], [1, 3, 6]), ([[0, -9, -9]], [0, -9, -18]), ([[-7, -4, -6, 2]], [-7, -11, -17, -15])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
