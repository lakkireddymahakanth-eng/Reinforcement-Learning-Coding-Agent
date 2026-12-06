def solve(steps):
    if steps < 0:
        return 0
    a, b = 1, 1
    for _ in range(steps):
        a, b = b, a + b
    return a
