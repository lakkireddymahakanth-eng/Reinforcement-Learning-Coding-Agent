def solve(items, steps):
    if not items:
        return []
    offset = steps % len(items)
    return items[-offset:] + items[:-offset] if offset else list(items)
