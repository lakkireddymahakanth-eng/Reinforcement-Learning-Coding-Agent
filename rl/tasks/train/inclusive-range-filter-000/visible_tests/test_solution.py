import pytest
from solution import solve

CASES = [([[1, 5, 2, 4], 2, 4], [2, 4])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
