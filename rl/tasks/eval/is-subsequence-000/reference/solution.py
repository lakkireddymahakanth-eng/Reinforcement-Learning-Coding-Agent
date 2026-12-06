def solve(candidate, text):
    position = 0
    for char in text:
        if position < len(candidate) and candidate[position] == char:
            position += 1
    return position == len(candidate)
