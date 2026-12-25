"""Longest Common Prefix: https://leetcode.com/problems/longest-common-prefix/

n = number of strings, m = length of the shortest string.
"""


def longest_common_prefix_brute(strs):
    """Try prefixes of the first string, longest first.
    O(n * k^2) time for a first string of length k."""
    if not strs:
        return ""
    first = strs[0]
    for length in range(len(first), -1, -1):
        prefix = first[:length]
        if all(s.startswith(prefix) for s in strs):
            return prefix
    return ""


def longest_common_prefix_sorted(strs):
    """Only the smallest and largest strings matter.
    O(n * L) time for strings of length up to L, O(m) space."""
    if not strs:
        return ""
    # the ends of the sorted order, without sorting
    low, high = min(strs), max(strs)
    for i, ch in enumerate(low):
        if ch != high[i]:
            return low[:i]
    return low


def longest_common_prefix(strs):
    """Compare column by column and stop at the first difference.
    O(n * m) time, O(n) space for the slice."""
    if not strs:
        return ""
    first = strs[0]
    for i, ch in enumerate(first):
        for s in strs[1:]:
            if i == len(s) or s[i] != ch:
                return first[:i]
    return first
