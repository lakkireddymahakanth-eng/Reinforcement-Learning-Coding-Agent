from collections import Counter

def solve(words, k):
    counts = Counter(words)
    return sorted(counts, key=lambda word: (-counts[word], word))[:max(0, k)]
