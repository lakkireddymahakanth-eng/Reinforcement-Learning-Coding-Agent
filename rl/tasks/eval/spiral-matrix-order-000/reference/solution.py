def solve(matrix):
    if not matrix or not matrix[0]:
        return []
    remaining = [list(row) for row in matrix]
    result = []
    while remaining:
        result.extend(remaining.pop(0))
        remaining = [list(row) for row in zip(*remaining)][::-1] if remaining else []
    return result
