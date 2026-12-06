import pytest
from solution import solve

CASES = [(['random access memory'], 'RAM')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
