"""Two Sum: https://leetcode.com/problems/two-sum/"""


def two_sum_brute(nums, target):
    """Try every pair. O(n^2) time, O(1) space."""
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                return [i, j]
    return []


def two_sum_sorted(nums, target):
    """Sort (index, value) pairs, then move two pointers.
    O(n log n) time, O(n) space."""
    pairs = sorted(enumerate(nums), key=lambda pair: pair[1])
    left, right = 0, len(pairs) - 1
    while left < right:
        total = pairs[left][1] + pairs[right][1]
        if total == target:
            return sorted([pairs[left][0], pairs[right][0]])
        if total < target:
            left += 1
        else:
            right -= 1
    return []


def two_sum(nums, target):
    """Remember each value's index and look up the complement.
    O(n) time, O(n) space."""
    seen = {}
    for i, num in enumerate(nums):
        if target - num in seen:
            return [seen[target - num], i]
        # store after the check, so an element never pairs with itself
        seen[num] = i
    return []
