def solve(number):
    root = 0
    while (root + 1) * (root + 1) <= number:
        root += 1
    return root
