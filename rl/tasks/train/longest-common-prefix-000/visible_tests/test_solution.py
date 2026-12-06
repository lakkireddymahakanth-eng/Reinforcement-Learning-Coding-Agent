import pytest
from solution import solve

CASES = [([['flower', 'flow', 'flight']], 'fl'), ([['bbac', 'bbac', 'bbac']], 'bbac'), ([['bababc', 'babcca', 'babac']], 'bab')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
