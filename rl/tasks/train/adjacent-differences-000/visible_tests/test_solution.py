import pytest
from solution import solve

CASES = [([[2, 5, 4]], [3, -1]), ([[-8, -3, -3, 9, -8, 9]], [5, 0, 12, -17, 17]), ([[5, -2, 7]], [-7, 9])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
