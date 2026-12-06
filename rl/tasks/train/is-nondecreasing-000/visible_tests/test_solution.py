import pytest
from solution import solve

CASES = [([[1, 1, 2]], True)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
