import pytest
from solution import solve

CASES = [([13], '1101'), ([2033], '11111110001'), ([4186], '1000001011010')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
