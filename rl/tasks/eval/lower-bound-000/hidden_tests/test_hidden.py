import pytest
from solution import solve

CASES = [([[1, 3, 5], 4], 2)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
