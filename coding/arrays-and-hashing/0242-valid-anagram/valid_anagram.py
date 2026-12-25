"""Valid Anagram: https://leetcode.com/problems/valid-anagram/"""
from collections import Counter


def is_anagram_brute(s, t):
    """Remove each character of s from a list copy of t.
    O(n^2) time, O(n) space."""
    if len(s) != len(t):
        return False
    remaining = list(t)
    for ch in s:
        if ch not in remaining:
            return False
        remaining.remove(ch)
    return True


def is_anagram_sort(s, t):
    """Compare the sorted letters. O(n log n) time, O(n) space."""
    return sorted(s) == sorted(t)


def is_anagram_counter(s, t):
    """Compare hash map counts. O(n) time. Works for any characters."""
    return Counter(s) == Counter(t)


def is_anagram(s, t):
    """Count up for s and down for t.
    O(n) time, O(1) space. Lowercase a-z only."""
    if len(s) != len(t):
        return False
    counts = [0] * 26
    for ch in s:
        counts[ord(ch) - ord("a")] += 1
    for ch in t:
        i = ord(ch) - ord("a")
        counts[i] -= 1
        if counts[i] < 0:
            return False
    return True
