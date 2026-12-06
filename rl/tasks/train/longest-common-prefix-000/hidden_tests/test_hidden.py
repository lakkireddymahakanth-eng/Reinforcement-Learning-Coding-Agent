import pytest
from solution import solve

CASES = [([['dog', 'race']], ''), ([['baacac', 'baaab']], 'baa'), ([['babb', 'ba']], 'ba'), ([['abb', 'abbacb', 'abbba']], 'abb'), ([['aaab']], 'aaab'), ([['abaa']], 'abaa'), ([['bbac', 'bba', 'bbab', 'bba']], 'bba'), ([['cbb']], 'cbb'), ([['babbb']], 'babbb'), ([['aaca', 'aaca', 'aac']], 'aac'), ([['c']], 'c'), ([['aca']], 'aca'), ([['bc']], 'bc')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
