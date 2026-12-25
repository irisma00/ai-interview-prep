"""Missing Number: https://leetcode.com/problems/missing-number/"""


def missing_number_brute(nums):
    """Look for each candidate in the list. O(n^2) time, O(1) space."""
    for candidate in range(len(nums) + 1):
        if candidate not in nums:
            return candidate


def missing_number_sort(nums):
    """After sorting, the first index that differs from its value is missing.
    O(n log n) time."""
    for i, num in enumerate(sorted(nums)):
        if i != num:
            return i
    return len(nums)


def missing_number_set(nums):
    """Same search with O(1) lookups. O(n) time, O(n) space."""
    seen = set(nums)
    for candidate in range(len(nums) + 1):
        if candidate not in seen:
            return candidate


def missing_number_xor(nums):
    """Equal numbers cancel under XOR, so only the missing one is left.
    O(n) time, O(1) space."""
    result = len(nums)
    for i, num in enumerate(nums):
        result ^= i ^ num
    return result


def missing_number(nums):
    """Expected sum of 0..n minus the actual sum. O(n) time, O(1) space."""
    n = len(nums)
    return n * (n + 1) // 2 - sum(nums)
