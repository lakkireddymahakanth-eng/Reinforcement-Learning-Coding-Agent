def solve(items, title):
    return list(items) + [{'id': len(items) + 1, 'title': title, 'done': False}]
