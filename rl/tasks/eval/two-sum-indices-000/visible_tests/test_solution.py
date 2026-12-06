import pytest
from solution import solve

CASES = [([[2, 7, 11, 15], 9], [0, 1])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
