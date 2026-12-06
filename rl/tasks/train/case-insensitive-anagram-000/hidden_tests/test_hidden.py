import pytest
from solution import solve

CASES = [(['hello', 'world'], False), (['c', 'cz'], False), (['aA', 'aA'], True), (['AAecaA', 'aEaaCAz'], False), (['', ''], True), (['dd', 'DDz'], False), (['bdBdBc', 'cbBdBd'], True), (['bBedcb', 'CDEbBBx'], False), (['ABcBd', 'AdcBB'], True), (['cBaAa', 'AaBacy'], False), (['a', 'a'], True), (['bba', 'BABz'], False), (['ABe', 'Eba'], True)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
