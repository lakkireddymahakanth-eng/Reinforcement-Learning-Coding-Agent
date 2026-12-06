import pytest
from solution import solve

CASES = [([[1, 2], ['a', 'b', 'c']], [1, 'a', 2, 'b', 'c'])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
