import pytest
from solution import solve

CASES = [([[0, -2, 4, 8, 8, 0], 0], [])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
