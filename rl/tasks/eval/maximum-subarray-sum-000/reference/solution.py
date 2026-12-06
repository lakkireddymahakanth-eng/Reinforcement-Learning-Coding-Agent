def solve(numbers):
    if not numbers:
        return None
    best = current = numbers[0]
    for value in numbers[1:]:
        current = max(value, current + value)
        best = max(best, current)
    return best
