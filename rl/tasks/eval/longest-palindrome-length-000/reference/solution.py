def solve(text):
    best = 0
    for center in range(len(text)):
        for left, right in ((center, center), (center, center + 1)):
            while left >= 0 and right < len(text) and text[left] == text[right]:
                best = max(best, right - left + 1)
                left -= 1
                right += 1
    return best
