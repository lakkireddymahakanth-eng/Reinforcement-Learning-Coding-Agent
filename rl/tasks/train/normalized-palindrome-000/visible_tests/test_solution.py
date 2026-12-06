import pytest
from solution import solve

CASES = [(['A man, a plan, a canal: Panama'], True)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
