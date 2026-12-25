"""Container With Most Water:
https://leetcode.com/problems/container-with-most-water/"""


def max_area_brute(height):
    """Try every pair of lines. O(n^2) time, O(1) space."""
    best = 0
    for i in range(len(height)):
        for j in range(i + 1, len(height)):
            best = max(best, (j - i) * min(height[i], height[j]))
    return best


def max_area(height):
    """Start wide and always move the shorter line. O(n) time, O(1) space."""
    left, right = 0, len(height) - 1
    best = 0
    while left < right:
        best = max(best, (right - left) * min(height[left], height[right]))
        if height[left] < height[right]:
            left += 1
        else:
            right -= 1
    return best
