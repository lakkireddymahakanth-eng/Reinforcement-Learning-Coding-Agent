import pytest
from solution import solve

CASES = [(['banana'], 'ban'), (['abbcca'], 'abc'), (['aacdc'], 'acd')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
