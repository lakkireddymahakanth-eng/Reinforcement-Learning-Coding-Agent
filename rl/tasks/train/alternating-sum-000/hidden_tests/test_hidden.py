import pytest
from solution import solve

CASES = [([(7,)], 7)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
