def solve(image, row, col, color):
    result = [list(line) for line in image]
    original = result[row][col]
    if original == color:
        return result
    stack = [(row, col)]
    result[row][col] = color
    while stack:
        r, c = stack.pop()
        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if (0 <= nr < len(result) and 0 <= nc < len(result[0])
                    and result[nr][nc] == original):
                result[nr][nc] = color
                stack.append((nr, nc))
    return result
