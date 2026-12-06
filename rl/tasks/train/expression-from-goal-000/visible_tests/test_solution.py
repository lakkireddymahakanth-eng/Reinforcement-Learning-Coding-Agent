import pytest
from solution import solve

CASES = [(['(1 + 2) * 2'], 6), (['((10 * 8 + (5 + 1)) * 0 + 1 * 6)'], 6), (['(3 * 3 - 1) + 6 + 4'], 18)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
