import pytest
from solution import solve

CASES = [([''], {}), (['a=y1yy&b=11'], {'a': 'y1yy', 'b': '11'}), (['c=1&b=y+y'], {'c': '1', 'b': 'y y'}), (['b=x+'], {'b': 'x '}), (['b=yy&b=+xy'], {'b': ' xy'}), (['b=+x&c=+'], {'b': ' x', 'c': ' '}), (['a=1+&b=++yx'], {'a': '1 ', 'b': '  yx'}), (['c=&a=+1+y'], {'c': '', 'a': ' 1 y'}), (['c=yx'], {'c': 'yx'}), (['a=y&b=1+x&a=y&b=xxx+'], {'a': 'y', 'b': 'xxx '}), (['b=y&b=+x&a=x'], {'b': ' x', 'a': 'x'}), (['b=&b=y11y&b=yx1'], {'b': 'yx1'}), (['c=&a='], {'c': '', 'a': ''})]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
