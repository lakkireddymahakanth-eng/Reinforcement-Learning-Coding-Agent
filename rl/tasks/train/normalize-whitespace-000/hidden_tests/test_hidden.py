import pytest
from solution import solve

CASES = [([' \t\n'], ''), (['code \n tan  '], 'code tan'), (['  Blue  Blue  bat  code  tan\t'], 'Blue Blue bat code tan'), ([' tree\tcode\ttan task\tblue \n '], 'tree code tan task blue'), (['  bat\ttea \n SKY \n '], 'bat tea SKY'), (['tree \n red  blue eat  Code  bat  '], 'tree red blue eat Code bat'), (['  nat  data\t'], 'nat data'), (['  code red \n tan\tcode\t'], 'code red tan code'), (['  love \n sky  sky\t'], 'love sky sky'), (['code\tbat \n tree nat tan  '], 'code bat tree nat tan'), ([' eat\tnat '], 'eat nat'), ([' SKY\t'], 'SKY'), ([' tea bat \n ate\teat \n node code '], 'tea bat ate eat node code')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
