def solve(path):
    return '/'.join(part for part in path.split('/') if part and part != '.')
