"""Letter Combinations of a Phone Number:
https://leetcode.com/problems/letter-combinations-of-a-phone-number/

n = number of digits. There are at most 4^n results, each of length n.
"""

PHONE = {
    "2": "abc", "3": "def", "4": "ghi", "5": "jkl",
    "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz",
}


def letter_combinations_iterative(digits):
    """Extend every prefix by one digit at a time.
    O(n * 4^n) time and space."""
    if not digits:
        return []
    combos = [""]
    for digit in digits:
        combos = [prefix + ch for prefix in combos for ch in PHONE[digit]]
    return combos


def letter_combinations(digits):
    """Backtracking: choose, explore, undo.
    O(n * 4^n) time, O(n) space besides the output."""
    if not digits:
        return []
    result, path = [], []

    def backtrack(i):
        if i == len(digits):
            result.append("".join(path))
            return
        for ch in PHONE[digits[i]]:
            path.append(ch)
            backtrack(i + 1)
            path.pop()

    backtrack(0)
    return result
