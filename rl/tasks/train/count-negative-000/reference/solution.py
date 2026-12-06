def solve(numbers):
    return sum(value < 0 for value in numbers)
