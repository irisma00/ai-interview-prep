"""Longest Palindromic Substring:
https://leetcode.com/problems/longest-palindromic-substring/"""


def longest_palindrome_brute(s):
    """Check every substring, longest first. O(n^3) time."""
    for length in range(len(s), 0, -1):
        for start in range(len(s) - length + 1):
            piece = s[start:start + length]
            if piece == piece[::-1]:
                return piece
    return ""


def longest_palindrome_dp(s):
    """s[i..j] is a palindrome if its ends match and its inside is one.
    O(n^2) time, O(n^2) space."""
    n = len(s)
    is_pal = [[False] * n for _ in range(n)]
    start, best = 0, 0
    for i in range(n - 1, -1, -1):  # row i needs row i + 1
        for j in range(i, n):
            if s[i] == s[j] and (j - i < 2 or is_pal[i + 1][j - 1]):
                is_pal[i][j] = True
                if j - i + 1 > best:
                    start, best = i, j - i + 1
    return s[start:start + best]


def longest_palindrome(s):
    """Expand around each of the 2n - 1 centers.
    O(n^2) time, O(1) extra space."""
    def expand(left, right):
        while left >= 0 and right < len(s) and s[left] == s[right]:
            left -= 1
            right += 1
        return left + 1, right  # the loop went one step too far on both sides

    start, end = 0, 0
    for i in range(len(s)):
        # odd, then even length
        for left, right in (expand(i, i), expand(i, i + 1)):
            if right - left > end - start:
                start, end = left, right
    return s[start:end]


def longest_palindrome_manacher(s):
    """Manacher: reuse the mirrored radius inside the current palindrome.
    O(n) time, O(n) space."""
    t = "#" + "#".join(s) + "#"
    radius = [0] * len(t)
    center = right = 0
    for i in range(len(t)):
        if i < right:
            radius[i] = min(right - i, radius[2 * center - i])
        while (i - radius[i] - 1 >= 0 and i + radius[i] + 1 < len(t)
               and t[i - radius[i] - 1] == t[i + radius[i] + 1]):
            radius[i] += 1
        if i + radius[i] > right:
            center, right = i, i + radius[i]
    length, middle = max((r, i) for i, r in enumerate(radius))
    start = (middle - length) // 2
    return s[start:start + length]
