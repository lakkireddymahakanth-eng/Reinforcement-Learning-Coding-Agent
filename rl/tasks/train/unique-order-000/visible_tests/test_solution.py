import pytest
from solution import solve

CASES = [([[0, 'x', 0, 'y', 'x']], [0, 'x', 'y'])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
