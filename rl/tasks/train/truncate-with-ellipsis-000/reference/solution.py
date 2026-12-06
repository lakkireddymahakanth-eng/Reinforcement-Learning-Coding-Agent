def solve(text, limit):
    if len(text) <= limit:
        return text
    if limit < 3:
        return text[:limit]
    return text[:max(0, limit - 3)] + '...'
