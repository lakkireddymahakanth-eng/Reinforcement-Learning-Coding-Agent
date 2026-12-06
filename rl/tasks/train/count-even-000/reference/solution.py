def solve(numbers):
    return sum(value % 2 == 0 for value in numbers)
