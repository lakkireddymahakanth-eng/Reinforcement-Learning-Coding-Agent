import pytest
from solution import solve

CASES = [(['A man, a plan, a canal: Panama'], True), (['By'], False), (['1Bb1'], True)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
