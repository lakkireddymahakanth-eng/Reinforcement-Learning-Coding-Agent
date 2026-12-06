import pytest
from solution import solve

CASES = [(['Autodev'], 'tdv'), (['uxcuyODD'], 'xcyDD'), (['uuDaD a'], 'DD ')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
