import pytest
from solution import solve

CASES = [([[2, -1, 7]], (-1, 7)), ([[-9, -4, -9, 2, 5, -9, 7, -1, 7]], (-9, 7)), ([[-7, -6]], (-7, -6))]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
