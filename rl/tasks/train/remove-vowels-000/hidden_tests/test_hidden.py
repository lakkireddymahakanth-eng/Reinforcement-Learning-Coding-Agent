import pytest
from solution import solve

CASES = [(['sky'], 'sky'), (['xyDOOD u'], 'xyDD '), (['Eb'], 'b'), (['iyDyibcy'], 'yDybcy'), ([' byyO cz'], ' byy cz'), (['OEz auyyD'], 'z yyD'), (['cccE'], 'ccc'), (['EuuyxbyEbc'], 'yxbybc'), (['zxzyDEc'], 'zxzyDc'), (['bEccD'], 'bccD'), (['O D'], ' D'), (['yyauxyic'], 'yyxyc'), (['c zxi O'], 'c zx ')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
