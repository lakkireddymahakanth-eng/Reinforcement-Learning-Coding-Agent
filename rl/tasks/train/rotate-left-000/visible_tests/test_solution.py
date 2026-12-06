import pytest
from solution import solve

CASES = [([[0, 1, 2, 3], 0], [0, 1, 2, 3])]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
