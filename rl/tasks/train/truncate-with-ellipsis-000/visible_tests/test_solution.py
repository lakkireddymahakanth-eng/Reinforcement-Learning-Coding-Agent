import pytest
from solution import solve

CASES = [(['abcdef', 4], 'a...'), (['seb', 1], 's'), (['nfjtklbzh', 8], 'nfjtk...')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
