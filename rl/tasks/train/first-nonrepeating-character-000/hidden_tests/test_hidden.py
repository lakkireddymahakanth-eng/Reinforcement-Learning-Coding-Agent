import pytest
from solution import solve

CASES = [(['aabb'], None), ([''], None), (['acdaabcc'], 'd'), (['bdadcd'], 'b'), (['bdbddcba'], 'c'), (['addd'], 'a'), (['aacac'], None), (['bdba'], 'd'), (['bcdc'], 'b'), (['bbababca'], 'c'), (['dbbcdac'], 'a'), (['abadbcdc'], None), (['daabc'], 'd')]

@pytest.mark.parametrize(('args', 'expected'), CASES)
def test_solve(args, expected):
    assert solve(*args) == expected
