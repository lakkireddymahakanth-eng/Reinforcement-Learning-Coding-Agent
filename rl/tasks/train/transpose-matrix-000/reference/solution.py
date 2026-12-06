def solve(matrix):
    return [list(column) for column in zip(*matrix)] if matrix else []
