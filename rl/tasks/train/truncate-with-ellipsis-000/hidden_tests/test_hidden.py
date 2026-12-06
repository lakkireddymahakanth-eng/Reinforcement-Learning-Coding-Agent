import pytest
from solution import solve

CASES = [(['short', 8], 'short'), (['abcdef', 2], 'ab'), (['lpqvpujjtg', 9], 'lpqvpu...'), (['eusxrftpyy', 1], 'e'), (['txwngft', 5], 'tx...'), (['zc', 1], 'z'), (['piexxraqdh', 6], 'pie...'), (['fsvbknd', 6], 'fsv...'), (['ity', 1], 'i'), (['awh', 1], 'a'), (['vynpd', 1], 'v'), (['uqyfirm', 6], 'uqy...'), (['jeftismt', 1], 'j'), (['bomxlii', 6], 'bom...')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
