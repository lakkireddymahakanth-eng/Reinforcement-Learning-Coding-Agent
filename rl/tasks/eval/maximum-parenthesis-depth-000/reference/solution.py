def solve(text):
    depth = best = 0
    for char in text:
        if char == '(':
            depth += 1
            best = max(best, depth)
        elif char == ')':
            depth -= 1
    return best
