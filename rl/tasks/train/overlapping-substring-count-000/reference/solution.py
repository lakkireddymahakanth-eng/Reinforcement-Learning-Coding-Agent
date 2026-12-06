def solve(text, target):
    if not target:
        return len(text) + 1
    return sum(text.startswith(target, index) for index in range(len(text) - len(target) + 1))
