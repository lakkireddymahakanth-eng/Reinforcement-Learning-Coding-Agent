def solve(numbers):
    total = 0
    result = []
    for value in numbers:
        total += value
        result.append(total)
    return result
