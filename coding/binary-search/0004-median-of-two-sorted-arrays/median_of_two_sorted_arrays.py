"""Median of Two Sorted Arrays:
https://leetcode.com/problems/median-of-two-sorted-arrays/

m and n are the lengths of the two arrays. At least one is not empty.
"""


def find_median_merge(a, b):
    """Merge up to the middle. O(m + n) time, O(1) extra space."""
    total = len(a) + len(b)
    i = j = 0
    previous = current = 0
    for _ in range(total // 2 + 1):
        previous = current
        if j == len(b) or (i < len(a) and a[i] <= b[j]):
            current = a[i]
            i += 1
        else:
            current = b[j]
            j += 1
    return float(current) if total % 2 else (previous + current) / 2


def find_median_kth(a, b):
    """Drop about k / 2 elements that cannot be the k-th smallest.
    O(log(m + n)) time."""
    def kth(k):  # k counts from 1
        i = j = 0
        while True:
            if i == len(a):
                return b[j + k - 1]
            if j == len(b):
                return a[i + k - 1]
            if k == 1:
                return min(a[i], b[j])
            next_i = min(i + k // 2, len(a))
            next_j = min(j + k // 2, len(b))
            if a[next_i - 1] <= b[next_j - 1]:
                k -= next_i - i
                i = next_i
            else:
                k -= next_j - j
                j = next_j

    total = len(a) + len(b)
    if total % 2:
        return float(kth(total // 2 + 1))
    return (kth(total // 2) + kth(total // 2 + 1)) / 2


def find_median(a, b):
    """Binary search the cut in the shorter array.
    O(log(min(m, n))) time, O(1) space."""
    if len(a) > len(b):
        a, b = b, a
    half = (len(a) + len(b) + 1) // 2  # size of the left half
    low, high = 0, len(a)
    while low <= high:
        i = (low + high) // 2  # elements of a in the left half
        j = half - i
        a_left = a[i - 1] if i > 0 else float("-inf")
        a_right = a[i] if i < len(a) else float("inf")
        b_left = b[j - 1] if j > 0 else float("-inf")
        b_right = b[j] if j < len(b) else float("inf")
        if a_left > b_right:
            high = i - 1
        elif b_left > a_right:
            low = i + 1
        elif (len(a) + len(b)) % 2:
            return float(max(a_left, b_left))
        else:
            return (max(a_left, b_left) + min(a_right, b_right)) / 2
    raise ValueError("inputs must be sorted and not both empty")
