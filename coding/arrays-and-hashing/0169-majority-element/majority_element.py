"""Majority Element: https://leetcode.com/problems/majority-element/

Every function assumes that a majority element (more than n // 2 copies)
exists.
"""


def majority_element_brute(nums):
    """Count each value with a full scan. O(n^2) time, O(1) space."""
    for candidate in nums:
        if sum(1 for num in nums if num == candidate) > len(nums) // 2:
            return candidate
    raise ValueError("no majority element")


def majority_element_counts(nums):
    """Count with a hash map. O(n) time, O(n) space."""
    counts = {}
    for num in nums:
        counts[num] = counts.get(num, 0) + 1
        if counts[num] > len(nums) // 2:
            return num
    raise ValueError("no majority element")


def majority_element_sort(nums):
    """The majority value must cover the middle position.
    O(n log n) time, O(n) space for the copy."""
    return sorted(nums)[len(nums) // 2]


def majority_element(nums):
    """Boyer-Moore voting: different values cancel in pairs.
    O(n) time, O(1) space."""
    candidate, votes = None, 0
    for num in nums:
        if votes == 0:
            candidate = num
        votes += 1 if num == candidate else -1
    return candidate
