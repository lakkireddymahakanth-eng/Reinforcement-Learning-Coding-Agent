import pytest
from solution import solve

CASES = [([[], 4], [])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
