def solve(index):
    a, b = 0, 1
    for _ in range(index):
        a, b = b, a + b
    return a
