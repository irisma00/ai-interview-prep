"""Counting, a stack, binary search and matrix products."""
import re
from collections import Counter


def find_first(values, target):
    # the answer is in values[low:high], or low is the end
    low, high = 0, len(values)
    while low < high:
        middle = (low + high) // 2
        if values[middle] < target:
            low = middle + 1
        else:
            high = middle
    return low if low < len(values) and values[low] == target else -1


CLOSER = {"(": ")", "[": "]", "{": "}"}


def bracket_error(text):
    """Return the index of the first bracket that breaks the rules, or None."""
    # (closer we need, index of its opener)
    waiting = []
    for i, char in enumerate(text):
        if char in CLOSER:
            waiting.append((CLOSER[char], i))
        elif char in CLOSER.values():
            if not waiting or waiting.pop()[0] != char:
                return i
    return waiting[0][1] if waiting else None


def is_balanced(text):
    return bracket_error(text) is None


def top_words(text, k):
    tally = Counter(re.findall(r"\w+", text.lower()))
    ranking = sorted(tally, key=lambda word: (-tally[word], word))
    return [(word, tally[word]) for word in ranking[:k]]


def matmul(left, right):
    inner = len(right)
    if not left or not right or any(len(row) != inner for row in left):
        raise ValueError("each row of left needs one value per row of right")
    width = len(right[0])
    product = []
    for row in left:
        out = [0] * width
        for weight, right_row in zip(row, right):
            for j in range(width):
                out[j] += weight * right_row[j]
        product.append(out)
    return product


def transpose(matrix):
    return [list(column) for column in zip(*matrix)]
