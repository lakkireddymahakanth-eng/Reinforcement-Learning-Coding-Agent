import pytest
from solution import solve

CASES = [([{'a': ['b'], 'b': ['c'], 'c': []}, 'a', 'c'], 2)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
