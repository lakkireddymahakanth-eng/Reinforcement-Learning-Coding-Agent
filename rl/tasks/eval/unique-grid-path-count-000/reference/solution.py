import math

def solve(rows, columns):
    return math.comb(rows + columns - 2, rows - 1)
