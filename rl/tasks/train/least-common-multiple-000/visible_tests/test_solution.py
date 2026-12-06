import pytest
from solution import solve

CASES = [([6, 8], 24)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
