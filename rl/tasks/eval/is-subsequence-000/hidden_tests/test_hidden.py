import pytest
from solution import solve

CASES = [(['aec', 'abcde'], False), (['', ''], True), (['decd', ''], False), (['', 'ecd'], True), (['dbad', ''], False), (['', 'daaac'], True), (['ecdb', 'dbb'], False), (['bd', 'bd'], True), (['abb', 'baebaecdc'], False), (['dbdbd', 'dbbdbddd'], True), (['d', 'acbceccbe'], False), (['e', 'ec'], True), (['bdda', ''], False)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
