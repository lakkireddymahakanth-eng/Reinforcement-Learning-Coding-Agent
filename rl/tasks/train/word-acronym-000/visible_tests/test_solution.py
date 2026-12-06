import pytest
from solution import solve

CASES = [(['random access memory'], 'RAM'), (['Code sky Blue'], 'CSB'), (['tree eat data'], 'TED')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
