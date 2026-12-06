import pytest
from solution import solve

CASES = [([(2, 2)], None)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
