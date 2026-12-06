def solve(matrix):
    return sum(matrix[index][index] for index in range(len(matrix)))
