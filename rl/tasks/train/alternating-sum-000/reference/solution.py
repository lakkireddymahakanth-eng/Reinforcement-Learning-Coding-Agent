def solve(numbers):
    return sum(value if index % 2 == 0 else -value for index, value in enumerate(numbers))
