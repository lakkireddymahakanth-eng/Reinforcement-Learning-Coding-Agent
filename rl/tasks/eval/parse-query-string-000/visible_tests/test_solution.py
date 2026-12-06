import pytest
from solution import solve

CASES = [(['a=1&b=two+words&a=3'], {'a': '3', 'b': 'two words'}), (['a=x&a=yx&a='], {'a': ''}), (['c=+&a='], {'c': ' ', 'a': ''})]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
