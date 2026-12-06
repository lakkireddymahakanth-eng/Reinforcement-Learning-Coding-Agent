def solve(text):
    return sum(char.isalpha() and char.isupper() for char in text)
