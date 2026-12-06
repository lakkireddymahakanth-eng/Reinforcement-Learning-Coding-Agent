def solve(left, right):
    return len(left) == len(right) and right in left + left
