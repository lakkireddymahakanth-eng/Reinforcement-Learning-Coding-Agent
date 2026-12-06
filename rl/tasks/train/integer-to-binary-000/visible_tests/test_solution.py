import pytest
from solution import solve

CASES = [([13], '1101')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
