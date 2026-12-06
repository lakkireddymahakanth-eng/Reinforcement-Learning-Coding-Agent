def solve(numbers):
    values = sorted(set(numbers), reverse=True)
    return values[1] if len(values) > 1 else None
