def solve(bits):
    best = current = 0
    for bit in bits:
        current = current + 1 if bit == 1 else 0
        best = max(best, current)
    return best
