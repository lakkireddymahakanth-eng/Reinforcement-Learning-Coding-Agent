import pytest
from solution import solve

CASES = [([''], {}), ([' nat tea  blue \n '], {'nat': 3, 'tea': 3, 'blue': 4}), ([' sky eat  green \n '], {'sky': 3, 'eat': 3, 'green': 5}), ([' sky sky\tCode \n code  tan node\t'], {'sky': 3, 'Code': 4, 'code': 4, 'tan': 3, 'node': 4}), ([' tea \n blue Blue \n code  '], {'tea': 3, 'blue': 4, 'Blue': 4, 'code': 4}), ([' tan\tSKY  '], {'tan': 3, 'SKY': 3}), (['love task SKY\tblue task\tlove \n '], {'love': 4, 'task': 4, 'SKY': 3, 'blue': 4}), ([' task  ate\tBlue\t'], {'task': 4, 'ate': 3, 'Blue': 4}), ([' Blue  nat \n node\tBlue\tBlue  blue\t'], {'Blue': 4, 'nat': 3, 'node': 4, 'blue': 4}), (['  eat  Code  Blue  red  task \n '], {'eat': 3, 'Code': 4, 'Blue': 4, 'red': 3, 'task': 4}), ([' '], {}), (['  green\t'], {'green': 5}), ([' eat\tnat \n love\t'], {'eat': 3, 'nat': 3, 'love': 4})]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
