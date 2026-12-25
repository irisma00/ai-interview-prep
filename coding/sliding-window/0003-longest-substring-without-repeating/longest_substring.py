"""Longest Substring Without Repeating Characters:
https://leetcode.com/problems/longest-substring-without-repeating-characters/

n = length of the string, k = size of the alphabet.
"""


def length_of_longest_substring_brute(s):
    """Extend from every start until a repeat.
    O(n^2) time and O(n) space, because s[start:] copies.

    The scan alone is O(n * k), since a run without repeats has at most k
    characters.
    """
    best = 0
    for start in range(len(s)):
        seen = set()
        for ch in s[start:]:
            if ch in seen:
                break
            seen.add(ch)
        best = max(best, len(seen))
    return best


def length_of_longest_substring(s):
    """Sliding window that jumps past the last copy of a repeat.
    O(n) time, O(min(n, k)) space."""
    last_seen = {}
    left = best = 0
    for right, ch in enumerate(s):
        # ignore copies that already left the window
        if last_seen.get(ch, -1) >= left:
            left = last_seen[ch] + 1
        last_seen[ch] = right
        best = max(best, right - left + 1)
    return best
