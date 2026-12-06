import pytest
from solution import solve

CASES = [([' \t\n'], '')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
