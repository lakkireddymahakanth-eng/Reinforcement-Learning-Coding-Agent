import pytest
from solution import solve

CASES = [([''], ''), (['NODE NAT ATE LOVE'], 'Node Nat Ate Love'), (['LOVE TEA LOVE'], 'Love Tea Love'), (['EAT sky CODE NAT'], 'Eat Sky Code Nat'), (['DATA NAT BLUE'], 'Data Nat Blue'), (['DATA EAT NODE ATE EAT'], 'Data Eat Node Ate Eat'), (['SKY GREEN CODE'], 'Sky Green Code'), (['cODE cODE ATE SKY TAN'], 'Code Code Ate Sky Tan'), (['cODE TAN NODE cODE'], 'Code Tan Node Code'), (['EAT ATE TAN TREE NAT SKY'], 'Eat Ate Tan Tree Nat Sky'), (['ATE ATE DATA'], 'Ate Ate Data'), (['GREEN cODE BLUE bLUE BAT'], 'Green Code Blue Blue Bat'), (['CODE NODE TASK'], 'Code Node Task')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
