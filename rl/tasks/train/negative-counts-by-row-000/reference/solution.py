def solve(matrix):
    return [sum(value < 0 for value in row) for row in matrix]
