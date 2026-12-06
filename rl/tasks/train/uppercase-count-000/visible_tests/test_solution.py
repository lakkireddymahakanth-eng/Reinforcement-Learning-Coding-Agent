import pytest
from solution import solve

CASES = [(['AbC!'], 2), (['a'], 0), (['B'], 1)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
