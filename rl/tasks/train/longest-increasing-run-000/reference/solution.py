def solve(numbers):
    best = current = 0
    previous = None
    for value in numbers:
        current = current + 1 if previous is not None and value > previous else 1
        best = max(best, current)
        previous = value
    return best
