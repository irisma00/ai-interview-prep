"""Roman to Integer: https://leetcode.com/problems/roman-to-integer/"""

VALUES = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
EXPANDED = {"IV": "IIII", "IX": "VIIII", "XL": "XXXX", "XC": "LXXXX",
           "CD": "CCCC", "CM": "DCCCC"}


def roman_to_int_expand(s):
    """Rewrite each subtractive pair as plain additions, then sum.
    O(n) time, O(n) space."""
    for pair, plain in EXPANDED.items():
        # strings are immutable: keep the returned value
        s = s.replace(pair, plain)
    return sum(VALUES[ch] for ch in s)


def roman_to_int(s):
    """Subtract a symbol when a larger one follows it, otherwise add it.
    O(n) time, O(1) space."""
    total = 0
    for i, ch in enumerate(s):
        if i + 1 < len(s) and VALUES[ch] < VALUES[s[i + 1]]:
            total -= VALUES[ch]
        else:
            total += VALUES[ch]
    return total
