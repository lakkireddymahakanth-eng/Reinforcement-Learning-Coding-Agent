from __future__ import annotations

from typing import TypeAlias

Case: TypeAlias = tuple[tuple[object, ...], object]
Problem: TypeAlias = tuple[str, str, str, str, tuple[Case, ...]]

TRAIN_PROBLEMS: tuple[Problem, ...] = (
    (
        "count-negative",
        "solve(numbers)",
        "Count how many integers in numbers are negative.",
        "def solve(numbers):\n    return sum(value < 0 for value in numbers)\n",
        ((([-2, 0, 4, -1],), 2), (([],), 0)),
    ),
    (
        "remove-value",
        "solve(values, target)",
        "Return a new list containing values except every item equal to target.",
        "def solve(values, target):\n    return [value for value in values if value != target]\n",
        ((([1, 2, 2, 3], 2), [1, 3]), (([], 1), [])),
    ),
    (
        "first-duplicate",
        "solve(values)",
        "Return the first value encountered for a second time, or None if all are unique.",
        "def solve(values):\n"
        "    seen = set()\n"
        "    for value in values:\n"
        "        if value in seen:\n"
        "            return value\n"
        "        seen.add(value)\n"
        "    return None\n",
        ((([3, 1, 3, 1],), 3), (([1, 2, 3],), None)),
    ),
    (
        "second-largest-distinct",
        "solve(numbers)",
        "Return the second-largest distinct integer, or None when fewer than two exist.",
        "def solve(numbers):\n"
        "    values = sorted(set(numbers), reverse=True)\n"
        "    return values[1] if len(values) > 1 else None\n",
        ((([4, 1, 4, 3],), 3), (((2, 2),), None)),
    ),
    (
        "move-zeros",
        "solve(numbers)",
        "Move all zero values to the end while preserving the order of other values.",
        "def solve(numbers):\n"
        "    return [value for value in numbers if value != 0] + "
        "[0] * numbers.count(0)\n",
        ((([0, 1, 0, 2],), [1, 2, 0, 0]), (([],), [])),
    ),
    (
        "prefix-sums",
        "solve(numbers)",
        "Return the running cumulative sum after each number.",
        "def solve(numbers):\n"
        "    total = 0\n"
        "    result = []\n"
        "    for value in numbers:\n"
        "        total += value\n"
        "        result.append(total)\n"
        "    return result\n",
        ((([1, 2, 3],), [1, 3, 6]), (([],), [])),
    ),
    (
        "alternating-sum",
        "solve(numbers)",
        "Return the sum of even-indexed values minus odd-indexed values.",
        "def solve(numbers):\n"
        "    return sum(value if index % 2 == 0 else -value "
        "for index, value in enumerate(numbers))\n",
        ((([5, 3, 2, 1],), 3), (((7,),), 7)),
    ),
    (
        "adjacent-differences",
        "solve(numbers)",
        "Return the difference between each value and the value immediately before it.",
        "def solve(numbers):\n"
        "    return [numbers[index + 1] - numbers[index] "
        "for index in range(len(numbers) - 1)]\n",
        ((([2, 5, 4],), [3, -1]), (((1,),), [])),
    ),
    (
        "count-even",
        "solve(numbers)",
        "Count the even integers in numbers.",
        "def solve(numbers):\n    return sum(value % 2 == 0 for value in numbers)\n",
        ((([1, 2, 4, 5],), 2), (([],), 0)),
    ),
    (
        "minimum-maximum",
        "solve(numbers)",
        "Return a pair containing the smallest and largest values, or None for an empty list.",
        "def solve(numbers):\n"
        "    return (min(numbers), max(numbers)) if numbers else None\n",
        ((([2, -1, 7],), (-1, 7)), (([],), None)),
    ),
    (
        "rotate-right",
        "solve(items, steps)",
        "Rotate items right by steps positions. Empty lists remain empty.",
        "def solve(items, steps):\n"
        "    if not items:\n"
        "        return []\n"
        "    offset = steps % len(items)\n"
        "    return items[-offset:] + items[:-offset] if offset else list(items)\n",
        ((([1, 2, 3], 1), [3, 1, 2]), (([], 4), [])),
    ),
    (
        "is-nondecreasing",
        "solve(numbers)",
        "Return True when numbers are in nondecreasing order.",
        "def solve(numbers):\n"
        "    return all(left <= right for left, right in zip(numbers, numbers[1:]))\n",
        ((([1, 1, 2],), True), (((2, 1),), False)),
    ),
    (
        "sorted-intersection",
        "solve(left, right)",
        "Return the shared integer values once each, in ascending order.",
        "def solve(left, right):\n    return sorted(set(left) & set(right))\n",
        ((([3, 1, 2], [2, 4, 1]), [1, 2]), (([], [1]), [])),
    ),
    (
        "symmetric-difference",
        "solve(left, right)",
        "Return values present in exactly one input list, sorted and without duplicates.",
        "def solve(left, right):\n    return sorted(set(left) ^ set(right))\n",
        ((([1, 2, 3], [2, 4]), [1, 3, 4]), (([], []), [])),
    ),
    (
        "transpose-matrix",
        "solve(matrix)",
        "Return the transpose of a rectangular matrix.",
        "def solve(matrix):\n"
        "    return [list(column) for column in zip(*matrix)] if matrix else []\n",
        ((([[1, 2, 3], [4, 5, 6]],), [[1, 4], [2, 5], [3, 6]]), (([],), [])),
    ),
    (
        "matrix-row-sums",
        "solve(matrix)",
        "Return one sum for each row of a numeric matrix.",
        "def solve(matrix):\n    return [sum(row) for row in matrix]\n",
        ((([[1, 2], [3, 4]],), [3, 7]), (([],), [])),
    ),
    (
        "main-diagonal-sum",
        "solve(matrix)",
        "Return the sum of the main diagonal of a square matrix.",
        "def solve(matrix):\n"
        "    return sum(matrix[index][index] for index in range(len(matrix)))\n",
        ((([[1, 2], [3, 4]],), 5), (([],), 0)),
    ),
    (
        "negative-counts-by-row",
        "solve(matrix)",
        "Return the number of negative values in each row of a matrix.",
        "def solve(matrix):\n"
        "    return [sum(value < 0 for value in row) for row in matrix]\n",
        ((([[-1, 2], [-3, -4]],), [1, 2]), (([],), [])),
    ),
    (
        "longest-increasing-run",
        "solve(numbers)",
        "Return the length of the longest strictly increasing contiguous run.",
        "def solve(numbers):\n"
        "    best = current = 0\n"
        "    previous = None\n"
        "    for value in numbers:\n"
        "        current = current + 1 if previous is not None and value > previous else 1\n"
        "        best = max(best, current)\n"
        "        previous = value\n"
        "    return best\n",
        ((([1, 2, 2, 3, 4],), 3), (([],), 0)),
    ),
    (
        "most-frequent-first",
        "solve(values)",
        "Return the most frequent value; break ties by whichever value appears first.",
        "def solve(values):\n"
        "    counts = {}\n"
        "    for value in values:\n"
        "        counts[value] = counts.get(value, 0) + 1\n"
        "    return max(counts, key=counts.get) if counts else None\n",
        (((["a", "b", "a", "b"],), "a"), (([],), None)),
    ),
    (
        "every-kth-item",
        "solve(items, step)",
        "Return items at indices 0, step, 2*step, and so on. step is positive.",
        "def solve(items, step):\n    return items[::step]\n",
        (((["a", "b", "c", "d"], 2), ["a", "c"]), (([], 3), [])),
    ),
    (
        "inclusive-range-filter",
        "solve(numbers, low, high)",
        "Return values between low and high, including both endpoints.",
        "def solve(numbers, low, high):\n"
        "    return [value for value in numbers if low <= value <= high]\n",
        ((([1, 5, 2, 4], 2, 4), [2, 4]), (((1, 2), 3, 1), [])),
    ),
    (
        "pairwise-sums",
        "solve(left, right)",
        "Add corresponding values from two lists, stopping when either list ends.",
        "def solve(left, right):\n    return [a + b for a, b in zip(left, right)]\n",
        ((([1, 2], [3, 4]), [4, 6]), (((1,), [2, 3]), [3])),
    ),
    (
        "interleave-lists",
        "solve(left, right)",
        "Alternate items from left and right, then append any remaining items.",
        "def solve(left, right):\n"
        "    result = []\n"
        "    for index in range(max(len(left), len(right))):\n"
        "        if index < len(left):\n"
        "            result.append(left[index])\n"
        "        if index < len(right):\n"
        "            result.append(right[index])\n"
        "    return result\n",
        ((([1, 2], ["a", "b", "c"]), [1, "a", 2, "b", "c"]), (([], ["x"]), ["x"])),
    ),
    (
        "collapse-adjacent-equals",
        "solve(values)",
        "Remove adjacent duplicates while keeping the first value in each run.",
        "def solve(values):\n"
        "    result = []\n"
        "    for value in values:\n"
        "        if not result or result[-1] != value:\n"
        "            result.append(value)\n"
        "    return result\n",
        ((([1, 1, 2, 2, 1],), [1, 2, 1]), (([],), [])),
    ),
    (
        "longest-ones",
        "solve(bits)",
        "Return the length of the longest consecutive run of 1 values.",
        "def solve(bits):\n"
        "    best = current = 0\n"
        "    for bit in bits:\n"
        "        current = current + 1 if bit == 1 else 0\n"
        "        best = max(best, current)\n"
        "    return best\n",
        ((([1, 1, 0, 1, 1, 1],), 3), (([],), 0)),
    ),
    (
        "reverse-word-order",
        "solve(text)",
        "Return the whitespace-separated words in reverse order, joined by one space.",
        "def solve(text):\n    return ' '.join(text.split()[::-1])\n",
        ((("  red   blue green ",), "green blue red"), (("",), "")),
    ),
    (
        "normalized-palindrome",
        "solve(text)",
        "Check whether alphanumeric characters read the same in either direction, ignoring case.",
        "def solve(text):\n"
        "    normalized = ''.join(char.lower() for char in text if char.isalnum())\n"
        "    return normalized == normalized[::-1]\n",
        ((("A man, a plan, a canal: Panama",), True), (("race a car",), False)),
    ),
    (
        "first-nonrepeating-character",
        "solve(text)",
        "Return the first character that occurs once, or None when no such character exists.",
        "def solve(text):\n"
        "    return next((char for char in text if text.count(char) == 1), None)\n",
        ((("swiss",), "w"), (("aabb",), None)),
    ),
    (
        "remove-vowels",
        "solve(text)",
        "Return text with English vowels removed, preserving the case of remaining characters.",
        "def solve(text):\n"
        "    return ''.join(char for char in text if char.lower() not in 'aeiou')\n",
        ((("Autodev",), "tdv"), (("sky",), "sky")),
    ),
    (
        "reverse-each-word",
        "solve(text)",
        "Reverse the characters in every whitespace-separated word and join with one space.",
        "def solve(text):\n"
        "    return ' '.join(word[::-1] for word in text.split())\n",
        ((("red blue",), "der eulb"), (("one",), "eno")),
    ),
    (
        "longest-common-prefix",
        "solve(words)",
        "Return the longest prefix shared by every word, or an empty string.",
        "def solve(words):\n"
        "    if not words:\n"
        "        return ''\n"
        "    prefix = words[0]\n"
        "    for word in words[1:]:\n"
        "        while not word.startswith(prefix):\n"
        "            prefix = prefix[:-1]\n"
        "            if not prefix:\n"
        "                return ''\n"
        "    return prefix\n",
        (((["flower", "flow", "flight"],), "fl"), ((["dog", "race"],), "")),
    ),
    (
        "word-length-map",
        "solve(text)",
        "Return a dictionary mapping each distinct whitespace-separated word to its length.",
        "def solve(text):\n"
        "    return {word: len(word) for word in text.split()}\n",
        ((("a bb a",), {"a": 1, "bb": 2}), (("",), {})),
    ),
    (
        "sentence-title-case",
        "solve(text)",
        "Capitalize each whitespace-separated word and lowercase its remaining letters.",
        "def solve(text):\n"
        "    return ' '.join(word[:1].upper() + word[1:].lower() for word in text.split())\n",
        ((("hELLO world",), "Hello World"), (("",), "")),
    ),
    (
        "case-insensitive-anagram",
        "solve(left, right)",
        "Return whether left and right contain the same characters, ignoring case.",
        "def solve(left, right):\n"
        "    return sorted(left.lower()) == sorted(right.lower())\n",
        ((("Listen", "silent"), True), (("hello", "world"), False)),
    ),
    (
        "string-rotation",
        "solve(left, right)",
        "Return whether right is a rotation of left. Two empty strings count as rotations.",
        "def solve(left, right):\n"
        "    return len(left) == len(right) and right in left + left\n",
        ((("abcd", "cdab"), True), (("abc", "acb"), False)),
    ),
    (
        "unique-characters",
        "solve(text)",
        "Remove repeated characters while preserving the first occurrence of each.",
        "def solve(text):\n    return ''.join(dict.fromkeys(text))\n",
        ((("banana",), "ban"), (("",), "")),
    ),
    (
        "character-frequency",
        "solve(text)",
        "Count each character in text, including spaces, and return a "
        "character-to-count dictionary.",
        "def solve(text):\n"
        "    counts = {}\n"
        "    for char in text:\n"
        "        counts[char] = counts.get(char, 0) + 1\n"
        "    return counts\n",
        ((("aab!",), {"a": 2, "b": 1, "!": 1}), (("",), {})),
    ),
    (
        "words-to-snake-case",
        "solve(text)",
        "Join whitespace-separated words with underscores and lowercase the result.",
        "def solve(text):\n    return '_'.join(text.lower().split())\n",
        ((("Hello   World",), "hello_world"), (("One",), "one")),
    ),
    (
        "truncate-with-ellipsis",
        "solve(text, limit)",
        "Truncate text to limit characters, adding ... when truncation is needed "
        "and limit is at least 3.",
        "def solve(text, limit):\n"
        "    if len(text) <= limit:\n"
        "        return text\n"
        "    if limit < 3:\n"
        "        return text[:limit]\n"
        "    return text[:max(0, limit - 3)] + '...'\n",
        (
            (("abcdef", 4), "a..."),
            (("short", 8), "short"),
            (("abcdef", 2), "ab"),
        ),
    ),
    (
        "word-acronym",
        "solve(text)",
        "Return the uppercase first letter of each whitespace-separated word.",
        "def solve(text):\n"
        "    return ''.join(word[0].upper() for word in text.split() if word)\n",
        ((("random access memory",), "RAM"), (("",), "")),
    ),
    (
        "normalize-slash-path",
        "solve(path)",
        "Remove empty and current-directory path components and join the rest "
        "with forward slashes.",
        "def solve(path):\n"
        "    return '/'.join(part for part in path.split('/') if part and part != '.')\n",
        ((("a//./b/",), "a/b"), (("/",), "")),
    ),
    (
        "uppercase-count",
        "solve(text)",
        "Count uppercase alphabetic characters in text.",
        "def solve(text):\n"
        "    return sum(char.isalpha() and char.isupper() for char in text)\n",
        ((("AbC!",), 2), (("abc",), 0)),
    ),
    (
        "sum-distinct",
        "solve(numbers)",
        "Return the sum of each distinct integer once.",
        "def solve(numbers):\n    return sum(set(numbers))\n",
        ((([1, 2, 2, 3],), 6), ((([],), 0))),
    ),
    (
        "greatest-common-divisor",
        "solve(a, b)",
        "Return the nonnegative greatest common divisor of two integers.",
        "def solve(a, b):\n"
        "    while b:\n"
        "        a, b = b, a % b\n"
        "    return abs(a)\n",
        (((54, 24), 6), (((0, 0), 0))),
    ),
    (
        "least-common-multiple",
        "solve(a, b)",
        "Return the nonnegative least common multiple; return zero if either input is zero.",
        "def solve(a, b):\n"
        "    if not a or not b:\n"
        "        return 0\n"
        "    left, right = abs(a), abs(b)\n"
        "    x, y = left, right\n"
        "    while y:\n"
        "        x, y = y, x % y\n"
        "    return left // x * right\n",
        (((6, 8), 24), (((0, 9), 0))),
    ),
    (
        "is-prime",
        "solve(number)",
        "Return whether number is a prime integer greater than one.",
        "def solve(number):\n"
        "    if number < 2:\n"
        "        return False\n"
        "    return all(number % divisor for divisor in range(2, int(number ** 0.5) + 1))\n",
        (((29,), True), (((1,), False))),
    ),
    (
        "primes-through-limit",
        "solve(limit)",
        "Return all prime integers less than or equal to limit in ascending order.",
        "def solve(limit):\n"
        "    result = []\n"
        "    for number in range(2, limit + 1):\n"
        "        if all(number % divisor for divisor in range(2, int(number ** 0.5) + 1)):\n"
        "            result.append(number)\n"
        "    return result\n",
        (((10,), [2, 3, 5, 7]), (((1,), []))),
    ),
    (
        "factorial",
        "solve(number)",
        "Return number factorial. number is a nonnegative integer.",
        "def solve(number):\n"
        "    result = 1\n"
        "    for value in range(2, number + 1):\n"
        "        result *= value\n"
        "    return result\n",
        (((5,), 120), (((0,), 1))),
    ),
    (
        "fibonacci-number",
        "solve(index)",
        "Return the Fibonacci number at zero-based index, with F(0)=0 and F(1)=1.",
        "def solve(index):\n"
        "    a, b = 0, 1\n"
        "    for _ in range(index):\n"
        "        a, b = b, a + b\n"
        "    return a\n",
        (((7,), 13), (((0,), 0))),
    ),
    (
        "digit-sum",
        "solve(number)",
        "Return the sum of the decimal digits of the absolute value of number.",
        "def solve(number):\n"
        "    return sum(int(digit) for digit in str(abs(number)))\n",
        (((-502,), 7), (((0,), 0))),
    ),
    (
        "reverse-integer",
        "solve(number)",
        "Reverse the decimal digits of an integer while preserving its sign.",
        "def solve(number):\n"
        "    sign = -1 if number < 0 else 1\n"
        "    return sign * int(str(abs(number))[::-1])\n",
        (((-120,), -21), (((0,), 0))),
    ),
    (
        "power-of-two",
        "solve(number)",
        "Return whether number is a positive power of two.",
        "def solve(number):\n"
        "    return number > 0 and number & (number - 1) == 0\n",
        (((64,), True), (((0,), False))),
    ),
    (
        "set-bit-count",
        "solve(number)",
        "Count the one bits in the binary representation of a nonnegative integer.",
        "def solve(number):\n    return bin(number).count('1')\n",
        (((23,), 4), (((0,), 0))),
    ),
    (
        "digital-root",
        "solve(number)",
        "Repeatedly sum decimal digits until one digit remains; use the absolute value.",
        "def solve(number):\n"
        "    number = abs(number)\n"
        "    while number >= 10:\n"
        "        number = sum(int(digit) for digit in str(number))\n"
        "    return number\n",
        (((9875,), 2), (((0,), 0))),
    ),
    (
        "integer-to-binary",
        "solve(number)",
        "Return the base-two representation of a nonnegative integer without a prefix.",
        "def solve(number):\n    return bin(number)[2:]\n",
        (((13,), "1101"), ((0,), "0")),
    ),
    (
        "integer-square-root",
        "solve(number)",
        "Return the floor of the square root of a nonnegative integer.",
        "def solve(number):\n"
        "    root = 0\n"
        "    while (root + 1) * (root + 1) <= number:\n"
        "        root += 1\n"
        "    return root\n",
        (((17,), 4), (((0,), 0))),
    ),
    (
        "proper-divisor-sum",
        "solve(number)",
        "Return the sum of positive divisors strictly smaller than number.",
        "def solve(number):\n"
        "    return sum(divisor for divisor in range(1, number) if number % divisor == 0)\n",
        (((12,), 16), (((1,), 0))),
    ),
    (
        "binomial-coefficient",
        "solve(n, k)",
        "Return the binomial coefficient n choose k for 0 <= k <= n.",
        "import math\n\n"
        "def solve(n, k):\n    return math.comb(n, k)\n",
        (((5, 2), 10), (((4, 0), 1))),
    ),
    (
        "overlapping-substring-count",
        "solve(text, target)",
        "Count occurrences of target in text, including overlapping matches.",
        "def solve(text, target):\n"
        "    if not target:\n"
        "        return len(text) + 1\n"
        "    return sum(text.startswith(target, index) "
        "for index in range(len(text) - len(target) + 1))\n",
        ((("aaaa", "aa"), 3), (("abc", "x"), 0)),
    ),
)

EVAL_PROBLEMS: tuple[Problem, ...] = (
    (
        "lower-bound",
        "solve(numbers, target)",
        "Return the first index where target could be inserted into sorted numbers.",
        "def solve(numbers, target):\n"
        "    low, high = 0, len(numbers)\n"
        "    while low < high:\n"
        "        middle = (low + high) // 2\n"
        "        if numbers[middle] < target:\n"
        "            low = middle + 1\n"
        "        else:\n"
        "            high = middle\n"
        "    return low\n",
        ((([1, 2, 2, 4], 2), 1), ((([1, 3, 5], 4), 2))),
    ),
    (
        "two-sum-indices",
        "solve(numbers, target)",
        "Return the first pair of distinct indices whose values sum to target, or None.",
        "def solve(numbers, target):\n"
        "    for left in range(len(numbers)):\n"
        "        for right in range(left + 1, len(numbers)):\n"
        "            if numbers[left] + numbers[right] == target:\n"
        "                return [left, right]\n"
        "    return None\n",
        ((([2, 7, 11, 15], 9), [0, 1]), ((([1, 2], 8), None))),
    ),
    (
        "maximum-subarray-sum",
        "solve(numbers)",
        "Return the largest sum of any nonempty contiguous subarray, or None if empty.",
        "def solve(numbers):\n"
        "    if not numbers:\n"
        "        return None\n"
        "    best = current = numbers[0]\n"
        "    for value in numbers[1:]:\n"
        "        current = max(value, current + value)\n"
        "        best = max(best, current)\n"
        "    return best\n",
        ((([-2, 1, -3, 4, -1, 2, 1, -5],), 6), ((([-3, -1, -2],), -1))),
    ),
    (
        "staircase-ways",
        "solve(steps)",
        "Count ways to climb steps by taking one or two steps at a time; zero has one way.",
        "def solve(steps):\n"
        "    if steps < 0:\n"
        "        return 0\n"
        "    a, b = 1, 1\n"
        "    for _ in range(steps):\n"
        "        a, b = b, a + b\n"
        "    return a\n",
        (((4,), 5), (((0,), 1))),
    ),
    (
        "can-attend-meetings",
        "solve(intervals)",
        "Return whether a person can attend all meetings. Touching endpoints do not overlap.",
        "def solve(intervals):\n"
        "    ordered = sorted(intervals)\n"
        "    return all(ordered[index - 1][1] <= ordered[index][0] "
        "for index in range(1, len(ordered)))\n",
        (
            (([(0, 10), (10, 20)],), True),
            (([(0, 5), (4, 8)],), False),
        ),
    ),
    (
        "rotate-matrix-clockwise",
        "solve(matrix)",
        "Rotate a rectangular matrix 90 degrees clockwise.",
        "def solve(matrix):\n"
        "    return [list(row) for row in zip(*matrix[::-1])] if matrix else []\n",
        ((([[1, 2, 3], [4, 5, 6]],), [[4, 1], [5, 2], [6, 3]]), (([],), [])),
    ),
    (
        "shortest-unweighted-path",
        "solve(graph, start, end)",
        "Return the fewest edge count between two nodes in an adjacency-list graph, or -1.",
        "from collections import deque\n\n"
        "def solve(graph, start, end):\n"
        "    queue = deque([(start, 0)])\n"
        "    seen = {start}\n"
        "    while queue:\n"
        "        node, distance = queue.popleft()\n"
        "        if node == end:\n"
        "            return distance\n"
        "        for neighbor in graph.get(node, []):\n"
        "            if neighbor not in seen:\n"
        "                seen.add(neighbor)\n"
        "                queue.append((neighbor, distance + 1))\n"
        "    return -1\n",
        (
            (({"a": ["b"], "b": ["c"], "c": []}, "a", "c"), 2),
            (({"x": [], "y": []}, "x", "y"), -1),
        ),
    ),
    (
        "graph-component-count",
        "solve(graph)",
        "Count connected components in an undirected adjacency-list graph.",
        "def solve(graph):\n"
        "    nodes = set(graph)\n"
        "    for neighbors in graph.values():\n"
        "        nodes.update(neighbors)\n"
        "    unseen = set(nodes)\n"
        "    components = 0\n"
        "    while unseen:\n"
        "        components += 1\n"
        "        stack = [unseen.pop()]\n"
        "        while stack:\n"
        "            node = stack.pop()\n"
        "            for neighbor in graph.get(node, []):\n"
        "                if neighbor in unseen:\n"
        "                    unseen.remove(neighbor)\n"
        "                    stack.append(neighbor)\n"
        "        \n"
        "    return components\n",
        (
            (({"a": ["b"], "b": ["a"], "c": []},), 2),
            (({},), 0),
        ),
    ),
    (
        "count-grid-islands",
        "solve(grid)",
        "Count four-directionally connected groups of 1 values in a rectangular grid.",
        "def solve(grid):\n"
        "    if not grid or not grid[0]:\n"
        "        return 0\n"
        "    rows, cols = len(grid), len(grid[0])\n"
        "    seen = set()\n"
        "    count = 0\n"
        "    for row in range(rows):\n"
        "        for col in range(cols):\n"
        "            if grid[row][col] != 1 or (row, col) in seen:\n"
        "                continue\n"
        "            count += 1\n"
        "            stack = [(row, col)]\n"
        "            seen.add((row, col))\n"
        "            while stack:\n"
        "                r, c = stack.pop()\n"
        "                for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):\n"
        "                    if (0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1\n"
        "                            and (nr, nc) not in seen):\n"
        "                        seen.add((nr, nc))\n"
        "                        stack.append((nr, nc))\n"
        "    return count\n",
        (
            (([[1, 1, 0], [0, 1, 0], [1, 0, 1]],), 3),
            (([[0, 0]],), 0),
        ),
    ),
    (
        "flood-fill",
        "solve(image, row, col, color)",
        "Return a copied image after replacing the 4-connected region at row,col with color.",
        "def solve(image, row, col, color):\n"
        "    result = [list(line) for line in image]\n"
        "    original = result[row][col]\n"
        "    if original == color:\n"
        "        return result\n"
        "    stack = [(row, col)]\n"
        "    result[row][col] = color\n"
        "    while stack:\n"
        "        r, c = stack.pop()\n"
        "        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):\n"
        "            if (0 <= nr < len(result) and 0 <= nc < len(result[0])\n"
        "                    and result[nr][nc] == original):\n"
        "                result[nr][nc] = color\n"
        "                stack.append((nr, nc))\n"
        "    return result\n",
        (
            (([[1, 1, 0], [1, 0, 0]], 0, 0, 2), [[2, 2, 0], [2, 0, 0]]),
            (([[0]], 0, 0, 3), [[3]]),
        ),
    ),
    (
        "decode-run-length",
        "solve(encoded)",
        "Decode [character, count] pairs into a string.",
        "def solve(encoded):\n"
        "    return ''.join(char * count for char, count in encoded)\n",
        ((([["a", 3], ["b", 1]],), "aaab"), (([],), "")),
    ),
    (
        "longest-unique-substring",
        "solve(text)",
        "Return the length of the longest substring with no repeated characters.",
        "def solve(text):\n"
        "    last_seen = {}\n"
        "    start = best = 0\n"
        "    for index, char in enumerate(text):\n"
        "        if char in last_seen and last_seen[char] >= start:\n"
        "            start = last_seen[char] + 1\n"
        "        last_seen[char] = index\n"
        "        best = max(best, index - start + 1)\n"
        "    return best\n",
        ((("abcabcbb",), 3), (("bbbbb",), 1)),
    ),
    (
        "edit-distance",
        "solve(left, right)",
        "Return the minimum insertions, deletions, and substitutions to change left into right.",
        "def solve(left, right):\n"
        "    row = list(range(len(right) + 1))\n"
        "    for i, char_left in enumerate(left, 1):\n"
        "        current = [i]\n"
        "        for j, char_right in enumerate(right, 1):\n"
        "            current.append(min(current[-1] + 1, row[j] + 1,\n"
        "                               row[j - 1] + (char_left != char_right)))\n"
        "        row = current\n"
        "    return row[-1]\n",
        ((("kitten", "sitting"), 3), (("", "abc"), 3)),
    ),
    (
        "minimum-coin-count",
        "solve(coins, amount)",
        "Return the fewest coins needed to make amount, or -1 if it cannot be made.",
        "def solve(coins, amount):\n"
        "    best = [0] + [amount + 1] * amount\n"
        "    for value in range(1, amount + 1):\n"
        "        for coin in coins:\n"
        "            if coin <= value:\n"
        "                best[value] = min(best[value], best[value - coin] + 1)\n"
        "    return best[amount] if best[amount] <= amount else -1\n",
        ((([1, 2, 5], 11), 3), ((([2], 3), -1))),
    ),
    (
        "top-k-frequent-words",
        "solve(words, k)",
        "Return the k most frequent words, breaking frequency ties lexicographically.",
        "from collections import Counter\n\n"
        "def solve(words, k):\n"
        "    counts = Counter(words)\n"
        "    return sorted(counts, key=lambda word: (-counts[word], word))[:max(0, k)]\n",
        (
            ((["i", "love", "i", "code", "love", "i"], 2), ["i", "love"]),
            ((["z", "a", "z", "a"], 1), ["a"]),
        ),
    ),
    (
        "group-anagrams",
        "solve(words)",
        "Group anagrams together while preserving first group and word order.",
        "def solve(words):\n"
        "    groups = {}\n"
        "    for word in words:\n"
        "        groups.setdefault(''.join(sorted(word)), []).append(word)\n"
        "    return list(groups.values())\n",
        (
            ((["eat", "tea", "tan", "ate", "nat", "bat"],),
             [["eat", "tea", "ate"], ["tan", "nat"], ["bat"]]),
            (([],), []),
        ),
    ),
    (
        "evaluate-postfix",
        "solve(tokens)",
        "Evaluate a valid postfix expression containing integers and +, -, and * operators.",
        "def solve(tokens):\n"
        "    stack = []\n"
        "    for token in tokens:\n"
        "        if token in {'+', '-', '*'}:\n"
        "            right, left = stack.pop(), stack.pop()\n"
        "            stack.append({'+': left + right, '-': left - right,\n"
        "                          '*': left * right}[token])\n"
        "        else:\n"
        "            stack.append(int(token))\n"
        "    return stack[-1]\n",
        (
            ((["2", "1", "+", "3", "*"],), 9),
            ((["4", "5", "-"],), -1),
        ),
    ),
    (
        "maximum-parenthesis-depth",
        "solve(text)",
        "Return the maximum nesting depth of parentheses in a valid string.",
        "def solve(text):\n"
        "    depth = best = 0\n"
        "    for char in text:\n"
        "        if char == '(':\n"
        "            depth += 1\n"
        "            best = max(best, depth)\n"
        "        elif char == ')':\n"
        "            depth -= 1\n"
        "    return best\n",
        (
            (("(1+(2*3)+((8)/4))+1",), 3),
            (("abc",), 0),
        ),
    ),
    (
        "minimum-grid-path-sum",
        "solve(grid)",
        "Return the minimum sum along a path from the top-left to bottom-right, moving right/down.",
        "def solve(grid):\n"
        "    if not grid or not grid[0]:\n"
        "        return 0\n"
        "    costs = [float('inf')] * len(grid[0])\n"
        "    costs[0] = 0\n"
        "    for row in grid:\n"
        "        for col, value in enumerate(row):\n"
        "            previous = costs[col - 1] if col else float('inf')\n"
        "            costs[col] = value + min(costs[col], previous)\n"
        "    return costs[-1]\n",
        ((([[1, 3, 1], [1, 5, 1], [4, 2, 1]],), 7), (([],), 0)),
    ),
    (
        "parse-query-string",
        "solve(query)",
        "Parse key=value pairs separated by &, with later duplicate keys replacing earlier ones.",
        "from urllib.parse import unquote_plus\n\n"
        "def solve(query):\n"
        "    result = {}\n"
        "    for pair in query.split('&'):\n"
        "        if pair:\n"
        "            key, _, value = pair.partition('=')\n"
        "            result[unquote_plus(key)] = unquote_plus(value)\n"
        "    return result\n",
        ((("a=1&b=two+words&a=3",), {"a": "3", "b": "two words"}), (("",), {})),
    ),
    (
        "spiral-matrix-order",
        "solve(matrix)",
        "Return matrix values in clockwise spiral order.",
        "def solve(matrix):\n"
        "    if not matrix or not matrix[0]:\n"
        "        return []\n"
        "    remaining = [list(row) for row in matrix]\n"
        "    result = []\n"
        "    while remaining:\n"
        "        result.extend(remaining.pop(0))\n"
        "        remaining = [list(row) for row in zip(*remaining)][::-1] if remaining else []\n"
        "    return result\n",
        ((([[1, 2, 3], [4, 5, 6]],), [1, 2, 3, 6, 5, 4]), ((([[1]],), [1]))),
    ),
    (
        "longest-palindrome-length",
        "solve(text)",
        "Return the length of the longest palindromic substring.",
        "def solve(text):\n"
        "    best = 0\n"
        "    for center in range(len(text)):\n"
        "        for left, right in ((center, center), (center, center + 1)):\n"
        "            while left >= 0 and right < len(text) and text[left] == text[right]:\n"
        "                best = max(best, right - left + 1)\n"
        "                left -= 1\n"
        "                right += 1\n"
        "    return best\n",
        (
            (("babad",), 3),
            (("cbbd",), 2),
        ),
    ),
    (
        "is-subsequence",
        "solve(candidate, text)",
        "Return whether candidate appears in text in order, not necessarily contiguously.",
        "def solve(candidate, text):\n"
        "    position = 0\n"
        "    for char in text:\n"
        "        if position < len(candidate) and candidate[position] == char:\n"
        "            position += 1\n"
        "    return position == len(candidate)\n",
        (
            (("ace", "abcde"), True),
            (("aec", "abcde"), False),
        ),
    ),
    (
        "unique-grid-path-count",
        "solve(rows, columns)",
        "Count paths through a grid moving only right or down; dimensions are positive.",
        "import math\n\n"
        "def solve(rows, columns):\n"
        "    return math.comb(rows + columns - 2, rows - 1)\n",
        (
            ((3, 7), 28),
            ((1, 1), 1),
        ),
    ),
    (
        "peak-index",
        "solve(numbers)",
        "Return the index of a local peak in a list with unequal adjacent values, or -1 if empty.",
        "def solve(numbers):\n"
        "    if not numbers:\n"
        "        return -1\n"
        "    low, high = 0, len(numbers) - 1\n"
        "    while low < high:\n"
        "        middle = (low + high) // 2\n"
        "        if numbers[middle] < numbers[middle + 1]:\n"
        "            low = middle + 1\n"
        "        else:\n"
        "            high = middle\n"
        "    return low\n",
        (
            (([1, 2, 3, 1],), 2),
            (([5],), 0),
        ),
    ),
)
