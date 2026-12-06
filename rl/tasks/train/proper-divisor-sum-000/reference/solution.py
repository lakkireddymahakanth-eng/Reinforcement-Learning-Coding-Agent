def solve(number):
    return sum(divisor for divisor in range(1, number) if number % divisor == 0)
