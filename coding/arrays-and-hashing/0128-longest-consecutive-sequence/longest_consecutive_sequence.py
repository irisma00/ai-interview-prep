"""Longest Consecutive Sequence:
https://leetcode.com/problems/longest-consecutive-sequence/"""


def longest_consecutive_brute(nums):
    """Extend a run from every number, scanning the list each time.
    O(n^3) time, O(1) space."""
    best = 0
    for num in nums:
        length = 1
        while num + length in nums:  # `in` on a list is O(n)
            length += 1
        best = max(best, length)
    return best


def longest_consecutive_sort(nums):
    """Sort, then scan. O(n log n) time, O(n) space for the copy."""
    if not nums:
        return 0
    nums = sorted(nums)
    best = run = 1
    for prev, cur in zip(nums, nums[1:]):
        if cur == prev:  # a duplicate neither extends nor breaks the run
            continue
        run = run + 1 if cur == prev + 1 else 1
        best = max(best, run)
    return best


def longest_consecutive(nums):
    """Count only from the start of each run. O(n) average time, O(n) space."""
    values = set(nums)
    best = 0
    for num in values:
        if num - 1 in values:  # not the start of a run
            continue
        end = num
        while end + 1 in values:
            end += 1
        best = max(best, end - num + 1)
    return best
