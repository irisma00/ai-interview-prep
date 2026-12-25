# 13. Roman to Integer
<!-- id: lc-13 | difficulty: Easy | related: lc-7, lc-9, lc-242 -->

## Problem

Convert a valid Roman numeral between 1 and 3999 to an integer. Symbols are added, except that a smaller symbol directly before a larger one is subtracted, as in IV = 4. [Full problem on LeetCode](https://leetcode.com/problems/roman-to-integer/).

Example: `"MCDXLIV"` is M + CD + XL + IV = 1000 + 400 + 40 + 4 = 1444.

Limits: 1 to 15 characters.

## Ask first

| Question | Why it matters |
|---|---|
| Is the input always a valid numeral? | The short solution is only correct for valid input. `"IC"` would give 99 without an error. |
| Only uppercase I, V, X, L, C, D, M? | Then a dictionary lookup never fails. |
| Is the range 1 to 3999? | No zero, no negatives, no bar notation for larger numbers. |
| Is it called once or millions of times? | With only 3999 possible inputs, a full lookup table is an option. |

## Key idea

A valid numeral goes from large to small. A smaller symbol stands before a larger one only in the six subtractive pairs:

| Pair | IV | IX | XL | XC | CD | CM |
|---|---|---|---|---|---|---|
| Value | 4 | 9 | 40 | 90 | 400 | 900 |

So one comparison with the next symbol is enough: smaller than the next means subtract, otherwise add.

## Approaches

Code: [`roman_to_integer.py`](roman_to_integer.py)

| Function | Idea | Time | Extra space |
|---|---|---|---|
| `roman_to_int_expand` | Replace each pair by plain additions (CM becomes DCCCC), then sum | O(n), six passes | O(n) |
| `roman_to_int` | One pass, compare with the next symbol | O(n) | O(1) |

The longest valid numeral is `MMMDCCCLXXXVIII` = 3888 with 15 characters, so both are constant time in practice.

A right-to-left scan works too. Keep the previous value, subtract the current one if it is smaller, and add it otherwise. This needs no bounds check.

## Pitfalls

- **Missing bounds check.** The last symbol has no next one. Test `i + 1 < len(s)` first.
- **Using `<=` instead of `<`.** Equal neighbors as in `II` must be added.
- **Ignoring the result of `s.replace`.** Strings are immutable, so `replace` returns a new one.
- **Assuming invalid input fails.** `"IIII"` returns 4 and `"IC"` returns 99, although neither is a standard numeral.

## Mock interview

**Interviewer:** Convert a Roman numeral, given as a string, to an integer.

**Candidate:** Let me restate it. There are seven symbols from I for 1 to M for 1000. Normally I add the values. In six cases a smaller symbol stands before a larger one and is subtracted, like IV for 4 or CM for 900.

**Interviewer:** Yes.

**Candidate:** Can I assume the input is a valid numeral? So I never see `"IIII"` or `"IC"`?

**Interviewer:** Assume it is valid for now.

**Candidate:** Only uppercase letters, not empty, and values from 1 to 3999?

**Interviewer:** Correct.

**Candidate:** Is it called once, or many times, for example inside a parser?

**Interviewer:** Start with a single call. We can talk about scale later.

**Candidate:** The input has at most 15 characters, so speed is not the problem. I want something simple and clearly correct.

The direct approach is to remove the special cases first. I replace each of the six pairs with its plain form, so CM becomes DCCCC and IV becomes IIII. Then I add up all characters. It is correct, but it lists the six rules by hand and builds a new string up to six times.

**Interviewer:** Can you avoid that?

**Candidate:** Yes. In a valid numeral the symbols go from large to small. The only time a smaller one comes before a larger one is in a subtractive pair. So I need one pass: if a symbol is smaller than the next one, I subtract it, otherwise I add it.

**Interviewer:** Code it.

**Candidate:**

```python
VALUES = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}


def roman_to_int(s):
    total = 0
    for i, ch in enumerate(s):
        if i + 1 < len(s) and VALUES[ch] < VALUES[s[i + 1]]:
            total -= VALUES[ch]
        else:
            total += VALUES[ch]
    return total
```

The bounds check covers the last symbol, which is always added. The comparison is strict, so the two symbols in II are both added.

**Interviewer:** Walk me through an example.

**Candidate:** `"MCDXLIV"`, which should be 1444.

| symbol | next | action | total |
|---|---|---|---|
| M | C | add 1000 | 1000 |
| C | D | smaller, subtract 100 | 900 |
| D | X | add 500 | 1400 |
| X | L | smaller, subtract 10 | 1390 |
| L | I | add 50 | 1440 |
| I | V | smaller, subtract 1 | 1439 |
| V | none | add 5 | 1444 |

**Interviewer:** What is the complexity?

**Candidate:** O(n) time for one pass and O(1) extra space, because the dictionary always has seven entries.

**Interviewer:** Which tests would you write?

**Candidate:** `"I"` for the smallest input. `"II"` for equal neighbors. `"IX"` for a subtraction at the end and `"XLII"` for one at the start, which is 42. `"MMMCMXCIX"` for the largest value, 3999. `"MMMDCCCLXXXVIII"` for the longest input, 3888. Since there are only 3999 values, I could also write the reverse conversion and test all of them.

**Interviewer:** Is there another way to write the loop?

**Candidate:** I can scan from right to left and keep the previous value. If the current value is smaller, I subtract it, otherwise I add it. It has the same complexity and needs no bounds check.

**Interviewer:** Now the input may be invalid. What changes?

**Candidate:** My function would return a wrong answer without any error. `"IIII"` gives 4 and `"IC"` gives 99. I would do a round trip: convert to an integer, convert that back to the standard numeral, and compare it with the input. I would also check the characters first and require a value from 1 to 3999. The range check is needed because a simple converter turns 4000 into `"MMMM"`, which would match.

**Interviewer:** How do you convert back?

**Candidate:** Greedy, with 13 values from large to small, pairs included.

```python
def int_to_roman(num):
    table = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
             (100, "C"), (90, "XC"),
             (50, "L"), (40, "XL"), (10, "X"), (9, "IX"),
             (5, "V"), (4, "IV"), (1, "I")]
    parts = []
    for value, symbol in table:
        count, num = divmod(num, value)
        parts.append(symbol * count)
    return "".join(parts)
```

For 1444 it takes one M and leaves 444, then CD leaves 44, then XL leaves 4, then IV.

**Interviewer:** Now it is called millions of times.

**Candidate:** There are only 3999 valid numerals. I would build a dictionary from numeral to integer once, using this converter. Each call is one lookup, and a missing key means the input is invalid. It costs a little startup time and memory, so I would only do it if profiling showed that this function matters.

**Interviewer:** Last one. The characters arrive one at a time.

**Candidate:** I hold one pending value. When a new symbol arrives, I subtract the pending value if it is smaller than the new one, otherwise I add it. The new symbol becomes the pending one. At the end I add what is pending. That is O(1) memory.

**Interviewer:** Good, thank you.
