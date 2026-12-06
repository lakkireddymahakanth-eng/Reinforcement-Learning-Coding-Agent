import pytest
from solution import solve

CASES = [(['aec', 'abcde'], False)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
