import pytest
from solution import solve

CASES = [(['/'], ''), (['/x/a/'], 'x/a'), (['.//src//src'], 'src/src'), (['//src'], 'src'), (['x/x/a/.'], 'x/x/a'), (['/./'], ''), (['/src/src//src/src/'], 'src/src/src/src'), (['/b/src/././'], 'b/src'), (['src/b//a/x/'], 'src/b/a/x'), (['a//b/.'], 'a/b'), (['x/b//x/.'], 'x/b/x'), (['b/.//src//src/'], 'b/src/src'), (['x/./src/a//a'], 'x/src/a/a')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
