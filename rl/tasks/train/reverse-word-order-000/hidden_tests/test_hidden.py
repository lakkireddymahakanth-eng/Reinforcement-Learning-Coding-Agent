import pytest
from solution import solve

CASES = [([''], ''), ([' Code Blue  red node \n node  '], 'node node red Blue Code'), (['  bat  tan \n ate  blue \n blue  '], 'blue blue ate tan bat'), ([' tea  blue '], 'blue tea'), ([' eat \n SKY  blue \n data \n tan\tdata '], 'data tan data blue SKY eat'), (['  bat love \n nat  SKY \n '], 'SKY nat love bat'), (['tea\ttask\tsky '], 'sky task tea'), (['  Blue  SKY\tSKY  bat  tree  nat\t'], 'nat tree bat SKY SKY Blue'), (['  tea \n red task  sky\tBlue love  '], 'love Blue sky task red tea'), ([' Blue  tea  tree  '], 'tree tea Blue'), (['blue\tgreen  '], 'green blue'), (['data node\t'], 'node data'), (['tan  love\tlove  tea Code\t'], 'Code tea love love tan')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
