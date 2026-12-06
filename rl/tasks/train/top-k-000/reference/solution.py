def solve(numbers, k):
    return sorted(numbers, reverse=True)[:max(0, k)]
