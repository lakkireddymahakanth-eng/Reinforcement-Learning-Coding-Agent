import pytest
from solution import solve

CASES = [(['bbbbb'], 1), (['dbaccd'], 4), (['db'], 2), (['acadad'], 3), (['bb'], 1), (['baabadca'], 4), (['cbbabbdd'], 2), (['cbaabad'], 3), (['b'], 1), (['dccaddbcadac'], 4), (['abbbccd'], 2), (['bcbcbacccab'], 3), (['aaa'], 1)]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
