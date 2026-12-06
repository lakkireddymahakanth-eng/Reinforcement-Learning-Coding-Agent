import pytest
from solution import solve

CASES = [([{'a': ['b'], 'b': ['a'], 'c': []}], 2), ([{'a': [], 'b': [], 'c': ['e'], 'd': [], 'e': ['c'], 'f': []}], 5), ([{'a': ['b'], 'b': ['a']}], 1)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
