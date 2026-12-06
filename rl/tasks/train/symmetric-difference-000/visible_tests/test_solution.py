import pytest
from solution import solve

CASES = [([[1, 2, 3], [2, 4]], [1, 3, 4])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
