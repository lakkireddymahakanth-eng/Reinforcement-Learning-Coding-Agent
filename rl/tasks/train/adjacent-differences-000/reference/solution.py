def solve(numbers):
    return [numbers[index + 1] - numbers[index] for index in range(len(numbers) - 1)]
