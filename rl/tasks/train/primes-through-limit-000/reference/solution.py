def solve(limit):
    result = []
    for number in range(2, limit + 1):
        if all(number % divisor for divisor in range(2, int(number ** 0.5) + 1)):
            result.append(number)
    return result
