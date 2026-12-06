import pytest
from solution import solve

CASES = [([['z', 'a', 'z', 'a'], 1], ['a'])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
