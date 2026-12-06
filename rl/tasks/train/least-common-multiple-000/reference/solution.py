def solve(a, b):
    if not a or not b:
        return 0
    left, right = abs(a), abs(b)
    x, y = left, right
    while y:
        x, y = y, x % y
    return left // x * right
