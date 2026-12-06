import pytest
from solution import solve

CASES = [(['a//./b/'], 'a/b'), (['/src/src/a/src'], 'src/src/a/src'), (['x//a/a/'], 'x/a/a')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
