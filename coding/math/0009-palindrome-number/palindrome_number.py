"""Palindrome Number: https://leetcode.com/problems/palindrome-number/"""


def is_palindrome_string(x):
    """Compare the text with its reverse. O(d) time and space for d digits."""
    text = str(x)
    return text == text[::-1]


def is_palindrome(x):
    """Reverse only the second half of the digits.
    O(d) time, O(1) space, no overflow risk."""
    # a last digit 0 would need a first digit 0
    if x < 0 or (x % 10 == 0 and x != 0):
        return False
    reversed_half = 0
    while x > reversed_half:
        x, digit = divmod(x, 10)
        reversed_half = reversed_half * 10 + digit
    # // 10 drops the middle digit
    return x == reversed_half or x == reversed_half // 10
