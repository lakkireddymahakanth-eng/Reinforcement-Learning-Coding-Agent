def solve(numbers):
    return [value for value in numbers if value != 0] + [0] * numbers.count(0)
