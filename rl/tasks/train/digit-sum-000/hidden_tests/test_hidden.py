import pytest
from solution import solve

CASES = [([0], 0), ([-60079], 22), ([69164], 26), ([35698], 31), ([-12126], 12), ([-67854], 30), ([46625], 23), ([-81729], 27), ([84130], 16), ([14103], 9), ([50500], 10), ([-50526], 18), ([3041], 8)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
