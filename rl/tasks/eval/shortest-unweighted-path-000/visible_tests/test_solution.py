import pytest
from solution import solve

CASES = [([{'a': ['b'], 'b': ['c'], 'c': []}, 'a', 'c'], 2), ([{'a': ['e', 'f'], 'b': ['a', 'e'], 'c': [], 'd': ['a'], 'e': [], 'f': ['d']}, 'f', 'e'], 3), ([{'a': [], 'b': ['c'], 'c': [], 'd': ['a', 'f'], 'e': ['f'], 'f': ['d']}, 'b', 'a'], -1)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
