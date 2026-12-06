import pytest
from solution import solve

CASES = [([5], 120), ([10], 3628800), ([11], 39916800)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
