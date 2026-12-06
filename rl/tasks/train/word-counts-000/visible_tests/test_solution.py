import pytest
from solution import solve

CASES = [(['Blue sky blue task0 SKY'], {'blue': 2, 'sky': 2, 'task0': 1}), (['tan '], {'tan': 1}), ([' ate \n node  nat '], {'ate': 1, 'node': 1, 'nat': 1})]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
