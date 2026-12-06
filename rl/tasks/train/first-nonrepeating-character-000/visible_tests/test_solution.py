import pytest
from solution import solve

CASES = [(['swiss'], 'w'), (['bbcabd'], 'c'), (['adcbdc'], 'a')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
