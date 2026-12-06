import pytest
from solution import solve

CASES = [(['aab!'], {'a': 2, 'b': 1, '!': 1}), ([' aaaa a'], {' ': 2, 'a': 5}), ([' '], {' ': 1})]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
