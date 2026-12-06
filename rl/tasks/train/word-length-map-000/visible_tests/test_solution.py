import pytest
from solution import solve

CASES = [(['a bb a'], {'a': 1, 'bb': 2})]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
