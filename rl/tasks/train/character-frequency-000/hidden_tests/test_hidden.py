import pytest
from solution import solve

CASES = [([''], {}), (['a!aa!!aab'], {'a': 5, '!': 3, 'b': 1}), (['a!! baa aa'], {'a': 5, '!': 2, ' ': 2, 'b': 1}), (['baba !!!'], {'b': 2, 'a': 2, ' ': 1, '!': 3}), (['bb!a'], {'b': 2, '!': 1, 'a': 1}), (['bab'], {'b': 2, 'a': 1}), (['b'], {'b': 1}), (['abaa! '], {'a': 3, 'b': 1, '!': 1, ' ': 1}), ([' !ab aaaa'], {' ': 2, '!': 1, 'a': 5, 'b': 1}), (['abb!!ab'], {'a': 2, 'b': 3, '!': 2}), (['a!aba!a ! '], {'a': 4, '!': 3, 'b': 1, ' ': 2}), (['bba!baaa a'], {'b': 3, 'a': 5, '!': 1, ' ': 1}), (['aba'], {'a': 2, 'b': 1})]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
