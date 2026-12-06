import pytest
from solution import solve

CASES = [([12], 16), ([74], 40), ([24], 36)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
