import pytest
from solution import solve

CASES = [([['2', '1', '+', '3', '*']], 9), ([['9', '4', '+', '5', '*', '7', '*', '8', '-']], 447), ([['8', '5', '-', '0', '+', '6', '*']], 18)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
