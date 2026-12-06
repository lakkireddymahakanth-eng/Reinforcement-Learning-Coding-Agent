def solve(text):
    return next((char for char in text if text.count(char) == 1), None)
