def solve(matrix):
    return [list(row) for row in zip(*matrix[::-1])] if matrix else []
