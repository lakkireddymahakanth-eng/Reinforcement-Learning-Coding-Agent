def solve(number):
    return number > 0 and number & (number - 1) == 0
