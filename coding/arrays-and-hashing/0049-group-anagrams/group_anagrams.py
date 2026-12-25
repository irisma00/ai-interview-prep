"""Group Anagrams: https://leetcode.com/problems/group-anagrams/

n = number of words, k = length of the longest word.
"""
from collections import defaultdict


def group_anagrams_sorted_key(words):
    """Use the sorted letters as the key.
    O(n * k log k) time, O(n * k) space."""
    groups = defaultdict(list)
    for word in words:
        groups["".join(sorted(word))].append(word)
    return list(groups.values())


def group_anagrams(words):
    """Use the 26 letter counts as the key.
    O(n * k) time, O(n * k) space. Lowercase a-z only."""
    groups = defaultdict(list)
    for word in words:
        counts = [0] * 26
        for ch in word:
            counts[ord(ch) - ord("a")] += 1
        # a list is not hashable, a tuple is
        groups[tuple(counts)].append(word)
    return list(groups.values())
