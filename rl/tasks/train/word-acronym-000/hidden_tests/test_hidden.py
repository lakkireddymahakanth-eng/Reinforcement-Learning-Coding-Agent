import pytest
from solution import solve

CASES = [([''], ''), (['Blue data'], 'BD'), (['data green Blue node red ate'], 'DGBNRA'), (['node'], 'N'), (['nat blue love'], 'NBL'), (['node red data nat SKY red'], 'NRDNSR'), (['tan'], 'T'), (['sky code Blue nat nat'], 'SCBNN'), (['tan tree tan'], 'TTT'), (['tan eat green ate sky'], 'TEGAS'), (['SKY tan SKY love red love'], 'STSLRL'), (['data code'], 'DC'), (['red eat task code'], 'RETC')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
