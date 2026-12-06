import pytest
from solution import solve

CASES = [([''], {}), (['  blue  love  Code\tBlue\tate\t'], {'blue': 2, 'love': 1, 'code': 1, 'ate': 1}), (['  ate\t'], {'ate': 1}), (['tree\tsky \n '], {'tree': 1, 'sky': 1}), (['  green Code  bat\teat  data\tnat  '], {'green': 1, 'code': 1, 'bat': 1, 'eat': 1, 'data': 1, 'nat': 1}), ([' data task  '], {'data': 1, 'task': 1}), ([' eat  green  '], {'eat': 1, 'green': 1}), (['  code code SKY\t'], {'code': 2, 'sky': 1}), (['tan \n eat\t'], {'tan': 1, 'eat': 1}), (['  red\tBlue\tCode\tSKY\ttea '], {'red': 1, 'blue': 1, 'code': 1, 'sky': 1, 'tea': 1}), ([' red \n data \n task \n code  red \n '], {'red': 2, 'data': 1, 'task': 1, 'code': 1}), (['  love\tnat  tan\t'], {'love': 1, 'nat': 1, 'tan': 1}), (['  tree\tblue\t'], {'tree': 1, 'blue': 1})]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
