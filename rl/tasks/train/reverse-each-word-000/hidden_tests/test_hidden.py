import pytest
from solution import solve

CASES = [(['one'], 'eno'), ([' eat Code \n '], 'tae edoC'), (['blue \n Blue  tea \n '], 'eulb eulB aet'), (['  tree  node  task \n eat \n ate \n nat '], 'eert edon ksat tae eta tan'), (['  tree  code\tgreen\t'], 'eert edoc neerg'), (['  Code \n love nat\tnode\tsky  '], 'edoC evol tan edon yks'), ([' task\tcode task\tlove\tCode  tan \n '], 'ksat edoc ksat evol edoC nat'), (['eat  task \n '], 'tae ksat'), (['  SKY \n Blue  Code\tgreen\t'], 'YKS eulB edoC neerg'), (['tan\tCode node ate  '], 'nat edoC edon eta'), (['tea Blue  green code red\tlove  '], 'aet eulB neerg edoc der evol'), (['  eat \n task \n data \n '], 'tae ksat atad'), ([' SKY \n node \n green tan Code \n SKY  '], 'YKS edon neerg nat edoC YKS')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
