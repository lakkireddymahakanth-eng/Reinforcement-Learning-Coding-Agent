"""Seeded input generators for every problem in the task bank.

Each generator returns one argument tuple that satisfies the problem's stated
preconditions (sorted inputs stay sorted, matrices stay square/rectangular, graphs
stay undirected where required, peaks are unique, and so on). Expected outputs are
never written by hand: ``build_dataset`` computes them by running the reference
solution, so generated hidden tests are differential tests against the reference.
"""

from __future__ import annotations

import random
import string
from collections.abc import Callable

Args = tuple[object, ...]
Generator = Callable[[random.Random], Args]

WORDS = ("red", "blue", "green", "sky", "task", "code", "love", "data", "node", "tree",
         "Blue", "SKY", "Code", "eat", "tea", "ate", "tan", "nat", "bat")


def _ints(rng: random.Random, lo: int = -9, hi: int = 9, n_lo: int = 0, n_hi: int = 10
          ) -> list[int]:
    return [rng.randint(lo, hi) for _ in range(rng.randint(n_lo, n_hi))]


def _text(rng: random.Random, alphabet: str, n_lo: int = 0, n_hi: int = 10) -> str:
    return "".join(rng.choice(alphabet) for _ in range(rng.randint(n_lo, n_hi)))


def _sentence(rng: random.Random, n_lo: int = 0, n_hi: int = 6, messy: bool = True) -> str:
    words = [rng.choice(WORDS) for _ in range(rng.randint(n_lo, n_hi))]
    if not messy:
        return " ".join(words)
    gaps = [rng.choice((" ", "  ", "\t", " \n ")) for _ in words]
    return rng.choice(("", " ", "  ")) + "".join(w + g for w, g in zip(words, gaps, strict=True))


def _matrix(rng: random.Random, rows: int, cols: int, lo: int = -9, hi: int = 9
            ) -> list[list[int]]:
    return [[rng.randint(lo, hi) for _ in range(cols)] for _ in range(rows)]


def _palindrome_or_not(rng: random.Random) -> str:
    half = _text(rng, "abcAB1 ,", 1, 6)
    if rng.random() < 0.5:
        return half + half[::-1].swapcase()
    return half + _text(rng, "xyz", 1, 3)


def _bracket_string(rng: random.Random) -> str:
    pairs = {"(": ")", "[": "]", "{": "}"}

    def balanced(depth: int) -> str:
        if depth == 0 or rng.random() < 0.3:
            return ""
        opener = rng.choice("([{")
        return opener + balanced(depth - 1) + pairs[opener] + balanced(depth - 1)

    text = balanced(4)
    if rng.random() < 0.5 and text:
        chars = list(text)
        index = rng.randrange(len(chars))
        chars[index] = rng.choice("()[]{}")
        if rng.random() < 0.3:
            rng.shuffle(chars)
        text = "".join(chars)
    return text


def _unique_pair_two_sum(rng: random.Random) -> Args:
    while True:
        numbers = rng.sample(range(-20, 30), rng.randint(2, 8))
        if rng.random() < 0.25:
            return (numbers, 100)
        i, j = sorted(rng.sample(range(len(numbers)), 2))
        target = numbers[i] + numbers[j]
        pairs = [(a, b) for a in range(len(numbers)) for b in range(a + 1, len(numbers))
                 if numbers[a] + numbers[b] == target]
        if len(pairs) == 1:
            return (numbers, target)


def _unimodal(rng: random.Random) -> Args:
    n = rng.randint(1, 9)
    peak = rng.randrange(n)
    values = sorted(rng.sample(range(100), n))
    left, right = values[:-1][: peak], values[:-1][peak:]
    return (sorted(left) + [values[-1]] + sorted(right, reverse=True),)


def _undirected_graph(rng: random.Random) -> Args:
    nodes = list("abcdefg")[: rng.randint(0, 7)]
    graph: dict[str, list[str]] = {node: [] for node in nodes}
    for _ in range(rng.randint(0, len(nodes))):
        a, b = rng.choice(nodes), rng.choice(nodes)
        if a != b and b not in graph[a]:
            graph[a].append(b)
            graph[b].append(a)
    return (graph,)


def _directed_graph(rng: random.Random) -> Args:
    nodes = list("abcdef")
    graph = {node: sorted(set(rng.sample(nodes, rng.randint(0, 2))) - {node}) for node in nodes}
    return (graph, rng.choice(nodes), rng.choice(nodes))


def _expression(rng: random.Random) -> Args:
    def build(depth: int) -> str:
        if depth == 0 or rng.random() < 0.3:
            return str(rng.randint(0, 12))
        left, right = build(depth - 1), build(depth - 1)
        expr = f"{left} {rng.choice('+-*')} {right}"
        return f"({expr})" if rng.random() < 0.5 else expr

    return (build(3),)


def _postfix(rng: random.Random) -> Args:
    tokens = [str(rng.randint(0, 9))]
    for _ in range(rng.randint(1, 4)):
        tokens += [str(rng.randint(0, 9)), rng.choice("+-*")]
    return (tokens,)


def _intervals(rng: random.Random) -> list[list[int]]:
    result = []
    for _ in range(rng.randint(0, 6)):
        start = rng.randint(0, 20)
        result.append([start, start + rng.randint(0, 5)])
    return result


def _todo(rng: random.Random) -> Args:
    items = [{"id": i + 1, "title": f"t{rng.randint(0, 99)}", "done": rng.random() < 0.5}
             for i in range(rng.randint(0, 4))]
    return (items, f"new-{rng.randint(0, 99)}")


def _prefixed_words(rng: random.Random) -> list[str]:
    if rng.random() < 0.15:
        return []
    prefix = _text(rng, "ab", 0, 3)
    return [prefix + _text(rng, "abc", 0, 3) for _ in range(rng.randint(1, 4))]


def _sorted_ints(rng: random.Random) -> list[int]:
    return sorted(_ints(rng, -10, 10, 0, 9))


def _prime_biased(rng: random.Random) -> Args:
    primes = [p for p in range(2, 200) if all(p % d for d in range(2, int(p**0.5) + 1))]
    return (rng.choice(primes) if rng.random() < 0.5 else rng.randint(-5, 200),)


def _anagram_pair(rng: random.Random) -> Args:
    left = _text(rng, "abcdeAB", 0, 7)
    chars = list(left.swapcase() if rng.random() < 0.5 else left)
    rng.shuffle(chars)
    right = "".join(chars)
    if rng.random() < 0.5:
        right += rng.choice("xyz")
    return (left, right)


def _rotation_pair(rng: random.Random) -> Args:
    left = _text(rng, "abcd", 0, 7)
    k = rng.randint(0, max(0, len(left)))
    right = left[k:] + left[:k]
    if rng.random() < 0.5:
        right = _text(rng, "abcd", len(left), len(left))
    return (left, right)


def _subsequence(rng: random.Random) -> Args:
    text = _text(rng, "abcde", 0, 9)
    if rng.random() < 0.5:
        candidate = "".join(ch for ch in text if rng.random() < 0.5)
    else:
        candidate = _text(rng, "abcde", 1, 4)
    return (candidate, text)


def _meetings(rng: random.Random) -> Args:
    meetings = []
    cursor = 0
    for _ in range(rng.randint(0, 5)):
        start = cursor + rng.randint(0, 3)
        end = start + rng.randint(1, 4)
        meetings.append((start, end))
        cursor = end
    if meetings and rng.random() < 0.5:
        start, end = meetings[rng.randrange(len(meetings))]
        meetings.append((start, end + 1))
    rng.shuffle(meetings)
    return (meetings,)


def _flood(rng: random.Random) -> Args:
    rows, cols = rng.randint(1, 4), rng.randint(1, 4)
    image = _matrix(rng, rows, cols, 0, 2)
    return (image, rng.randrange(rows), rng.randrange(cols), rng.randint(0, 3))


def _query(rng: random.Random) -> Args:
    pairs = [f"{rng.choice('abc')}={_text(rng, 'xy+1', 0, 4)}" for _ in range(rng.randint(0, 4))]
    return ("&".join(pairs),)


def _path(rng: random.Random) -> Args:
    parts = [rng.choice(("a", "b", "src", ".", "", "x")) for _ in range(rng.randint(0, 6))]
    return (rng.choice(("", "/")) + "/".join(parts) + rng.choice(("", "/")),)


def _power_of_two_biased(rng: random.Random) -> Args:
    return (2 ** rng.randint(0, 12) if rng.random() < 0.5 else rng.randint(-8, 300),)


def _nondecreasing(rng: random.Random) -> Args:
    values = _ints(rng, 0, 9, 0, 7)
    return (sorted(values) if rng.random() < 0.5 else values,)


def _coins(rng: random.Random) -> Args:
    coins = sorted(set(rng.sample(range(1, 12), rng.randint(1, 3))))
    if rng.random() < 0.3 and 1 in coins:
        coins.remove(1)
    return (coins or [3], rng.randint(0, 30))


GENERATORS: dict[str, Generator] = {
    # Legacy templates.
    "sum-positive": lambda r: (_ints(r, -15, 20),),
    "normalize-whitespace": lambda r: (_sentence(r),),
    "unique-order": lambda r: ([r.choice((0, 1, 2, "x", "y")) for _ in range(r.randint(0, 9))],),
    "rotate-left": lambda r: (_ints(r, 0, 20, 0, 6), r.randint(0, 12)),
    "flatten-one-level": lambda r: ([_ints(r, 0, 9, 0, 3) for _ in range(r.randint(0, 4))],),
    "merge-sorted": lambda r: (_sorted_ints(r), _sorted_ints(r)),
    "word-counts": lambda r: (_sentence(r),),
    "top-k": lambda r: (_ints(r, -9, 20, 0, 8), r.randint(-1, 6)),
    "todo-add-from-goal": _todo,
    "expression-from-goal": _expression,
    "balanced-brackets": lambda r: (_bracket_string(r),),
    "binary-search": lambda r: (_sorted_ints(r), r.randint(-10, 10)),
    "chunk-list": lambda r: (_ints(r, 0, 9, 0, 9), r.randint(1, 4)),
    "run-length-encode": lambda r: (_text(r, "aab", 0, 9),),
    "merge-intervals": lambda r: (_intervals(r),),
    # Problem bank: train.
    "count-negative": lambda r: (_ints(r),),
    "remove-value": lambda r: (_ints(r, 0, 4), r.randint(0, 4)),
    "first-duplicate": lambda r: (_ints(r, 0, 8, 0, 7),),
    "second-largest-distinct": lambda r: (_ints(r, -5, 5, 0, 6),),
    "move-zeros": lambda r: (_ints(r, 0, 3),),
    "prefix-sums": lambda r: (_ints(r),),
    "alternating-sum": lambda r: (_ints(r),),
    "adjacent-differences": lambda r: (_ints(r),),
    "count-even": lambda r: (_ints(r),),
    "minimum-maximum": lambda r: (_ints(r),),
    "rotate-right": lambda r: (_ints(r, 0, 20, 0, 6), r.randint(0, 12)),
    "is-nondecreasing": _nondecreasing,
    "sorted-intersection": lambda r: (_ints(r, 0, 8), _ints(r, 0, 8)),
    "symmetric-difference": lambda r: (_ints(r, 0, 8), _ints(r, 0, 8)),
    "transpose-matrix": lambda r: (_matrix(r, r.randint(1, 4), r.randint(1, 4)),),
    "matrix-row-sums": lambda r: (_matrix(r, r.randint(0, 4), r.randint(1, 4)),),
    "main-diagonal-sum": lambda r: (_matrix(r, n := r.randint(1, 4), n),),
    "negative-counts-by-row": lambda r: (_matrix(r, r.randint(0, 4), r.randint(1, 4)),),
    "longest-increasing-run": lambda r: (_ints(r, 0, 6),),
    "most-frequent-first": lambda r: ([r.choice("abcd") for _ in range(r.randint(0, 8))],),
    "every-kth-item": lambda r: (list(_text(r, "abcdef", 0, 9)), r.randint(1, 4)),
    "inclusive-range-filter": lambda r: (_ints(r), (lo := r.randint(-5, 3)), lo + r.randint(0, 6)),
    "pairwise-sums": lambda r: (_ints(r, n_hi=6), _ints(r, n_hi=6)),
    "interleave-lists": lambda r: (_ints(r, n_hi=5), list(_text(r, "abc", 0, 5))),
    "collapse-adjacent-equals": lambda r: (_ints(r, 0, 2),),
    "longest-ones": lambda r: (_ints(r, 0, 1, 0, 12),),
    "reverse-word-order": lambda r: (_sentence(r, 1),),
    "normalized-palindrome": lambda r: (_palindrome_or_not(r),),
    "first-nonrepeating-character": lambda r: (_text(r, "abcd", 0, 8),),
    "remove-vowels": lambda r: (_text(r, "aEiOubcDxyz ", 0, 10),),
    "reverse-each-word": lambda r: (_sentence(r, 1),),
    "longest-common-prefix": lambda r: (_prefixed_words(r),),
    "word-length-map": lambda r: (_sentence(r),),
    "sentence-title-case": lambda r: (_sentence(r, 1, messy=False).swapcase(),),
    "case-insensitive-anagram": _anagram_pair,
    "string-rotation": _rotation_pair,
    "unique-characters": lambda r: (_text(r, "aabbcd", 0, 10),),
    "character-frequency": lambda r: (_text(r, "aab !", 0, 10),),
    "words-to-snake-case": lambda r: (_sentence(r, 1),),
    "truncate-with-ellipsis": lambda r: ((t := _text(r, string.ascii_lowercase, 0, 10)),
                                         r.randint(0, len(t) + 2)),
    "word-acronym": lambda r: (_sentence(r, 1, messy=False),),
    "normalize-slash-path": _path,
    "uppercase-count": lambda r: (_text(r, "aBcD1!", 0, 10),),
    "sum-distinct": lambda r: (_ints(r, -4, 6),),
    "greatest-common-divisor": lambda r: (r.randint(-60, 60), r.randint(-60, 60)),
    "least-common-multiple": lambda r: (r.randint(-20, 20), r.randint(-20, 20)),
    "is-prime": _prime_biased,
    "primes-through-limit": lambda r: (r.randint(-2, 60),),
    "factorial": lambda r: (r.randint(0, 15),),
    "fibonacci-number": lambda r: (r.randint(0, 25),),
    "digit-sum": lambda r: (r.randint(-99999, 99999),),
    "reverse-integer": lambda r: (r.randint(-9999, 9999),),
    "power-of-two": _power_of_two_biased,
    "set-bit-count": lambda r: (r.randint(0, 5000),),
    "digital-root": lambda r: (r.randint(-99999, 99999),),
    "integer-to-binary": lambda r: (r.randint(0, 5000),),
    "integer-square-root": lambda r: (r.choice((r.randint(0, 50), r.randint(0, 10**6))),),
    "proper-divisor-sum": lambda r: (r.randint(1, 100),),
    "binomial-coefficient": lambda r: ((n := r.randint(0, 18)), r.randint(0, n)),
    "overlapping-substring-count": lambda r: (_text(r, "ab", 0, 10), _text(r, "ab", 1, 3)),
    # Problem bank: held-out.
    "lower-bound": lambda r: (_sorted_ints(r), r.randint(-11, 11)),
    "two-sum-indices": _unique_pair_two_sum,
    "maximum-subarray-sum": lambda r: (_ints(r),),
    "staircase-ways": lambda r: (r.randint(0, 30),),
    "can-attend-meetings": _meetings,
    "rotate-matrix-clockwise": lambda r: (_matrix(r, r.randint(1, 4), r.randint(1, 4)),),
    "shortest-unweighted-path": _directed_graph,
    "graph-component-count": _undirected_graph,
    "count-grid-islands": lambda r: (_matrix(r, r.randint(1, 5), r.randint(1, 5), 0, 1),),
    "flood-fill": _flood,
    "decode-run-length": lambda r: ([[r.choice("abc"), r.randint(1, 4)]
                                     for _ in range(r.randint(0, 4))],),
    "longest-unique-substring": lambda r: (_text(r, "abcd", 0, 12),),
    "edit-distance": lambda r: (_text(r, "abc", 0, 7), _text(r, "abc", 0, 7)),
    "minimum-coin-count": _coins,
    "top-k-frequent-words": lambda r: ([r.choice(WORDS[:6]) for _ in range(r.randint(1, 10))],
                                       r.randint(1, 3)),
    "group-anagrams": lambda r: ([r.choice(WORDS[13:]) for _ in range(r.randint(0, 7))],),
    "evaluate-postfix": _postfix,
    "maximum-parenthesis-depth": lambda r: (_bracket_string_parens(r),),
    "minimum-grid-path-sum": lambda r: (_matrix(r, r.randint(1, 4), r.randint(1, 4), 0, 9),),
    "parse-query-string": _query,
    "spiral-matrix-order": lambda r: (_matrix(r, r.randint(1, 4), r.randint(1, 4)),),
    "longest-palindrome-length": lambda r: (_text(r, "aba", 1, 10),),
    "is-subsequence": _subsequence,
    "unique-grid-path-count": lambda r: (r.randint(1, 8), r.randint(1, 8)),
    "peak-index": _unimodal,
}


def _bracket_string_parens(rng: random.Random) -> str:
    def build(depth: int) -> str:
        if depth == 0 or rng.random() < 0.35:
            return str(rng.randint(0, 9))
        inner = build(depth - 1) + rng.choice("+*") + build(depth - 1)
        return f"({inner})" if rng.random() < 0.7 else inner

    return build(5)
