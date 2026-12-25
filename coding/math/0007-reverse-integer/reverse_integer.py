"""Reverse Integer: https://leetcode.com/problems/reverse-integer/

Return 0 when the reversed value does not fit in a signed 32-bit integer.
"""

INT_MIN, INT_MAX = -2**31, 2**31 - 1


def reverse_string(x):
    """Reverse the text.
    O(d) time and space for d digits. Uses a value that may pass 32 bits."""
    sign = -1 if x < 0 else 1
    result = sign * int(str(abs(x))[::-1])
    return result if INT_MIN <= result <= INT_MAX else 0


def reverse(x):
    """Move digits one by one and check the limit before each step.
    O(d) time, O(1) space."""
    sign = -1 if x < 0 else 1
    limit = INT_MAX if sign == 1 else -INT_MIN
    x = abs(x)  # in Python, % on a negative number would give the wrong digit
    result = 0
    while x:
        x, digit = divmod(x, 10)
        # result * 10 + digit would pass the limit
        if result > (limit - digit) // 10:
            return 0
        result = result * 10 + digit
    return sign * result
