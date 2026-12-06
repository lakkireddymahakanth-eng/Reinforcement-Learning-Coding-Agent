import pytest
from solution import solve

CASES = [(['One'], 'one'), (['  eat  bat \n Blue '], 'eat_bat_blue'), (['eat  bat\t'], 'eat_bat'), (['  tree \n sky\t'], 'tree_sky'), ([' sky\tred tan  '], 'sky_red_tan'), (['  tan  green '], 'tan_green'), ([' Blue \n code\ttree tea\t'], 'blue_code_tree_tea'), ([' code bat Code  eat '], 'code_bat_code_eat'), (['  Code '], 'code'), (['bat \n green '], 'bat_green'), (['  eat \n '], 'eat'), (['eat\ttask \n tan nat '], 'eat_task_tan_nat'), (['  green data \n ate  bat  '], 'green_data_ate_bat')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
