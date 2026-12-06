import pytest
from solution import solve

CASES = [([['i', 'love', 'i', 'code', 'love', 'i'], 2], ['i', 'love'])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
