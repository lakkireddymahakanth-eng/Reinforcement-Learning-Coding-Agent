def solve(grid):
    if not grid or not grid[0]:
        return 0
    costs = [float('inf')] * len(grid[0])
    costs[0] = 0
    for row in grid:
        for col, value in enumerate(row):
            previous = costs[col - 1] if col else float('inf')
            costs[col] = value + min(costs[col], previous)
    return costs[-1]
