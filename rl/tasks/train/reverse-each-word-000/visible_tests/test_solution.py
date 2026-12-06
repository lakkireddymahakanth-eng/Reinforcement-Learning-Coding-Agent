import pytest
from solution import solve

CASES = [(['red blue'], 'der eulb')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
