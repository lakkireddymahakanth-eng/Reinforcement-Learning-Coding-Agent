import pytest
from solution import solve

CASES = [([['dog', 'race']], '')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
