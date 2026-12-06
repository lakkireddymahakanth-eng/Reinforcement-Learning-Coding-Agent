import pytest
from solution import solve

CASES = [(['one'], 'eno')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
