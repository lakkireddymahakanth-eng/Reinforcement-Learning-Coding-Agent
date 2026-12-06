def solve(left, right):
    row = list(range(len(right) + 1))
    for i, char_left in enumerate(left, 1):
        current = [i]
        for j, char_right in enumerate(right, 1):
            current.append(min(current[-1] + 1, row[j] + 1,
                               row[j - 1] + (char_left != char_right)))
        row = current
    return row[-1]
