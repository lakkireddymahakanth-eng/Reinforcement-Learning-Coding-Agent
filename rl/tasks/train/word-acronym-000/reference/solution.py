def solve(text):
    return ''.join(word[0].upper() for word in text.split() if word)
