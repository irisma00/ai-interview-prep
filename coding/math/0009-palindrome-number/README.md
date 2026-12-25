# 9. Palindrome Number
<!-- id: lc-9 | difficulty: Easy | related: lc-7, lc-5 -->

## Problem

Decide whether an integer reads the same from left to right and from right to left. A minus sign counts, so negative numbers never do. A bonus question asks for a solution without a string. [Full problem on LeetCode](https://leetcode.com/problems/palindrome-number/).

Example: 1331 and 12321 are palindromes. -7 and 40 are not.

Limits: signed 32-bit integers.

## Ask first

| Question | Why it matters |
|---|---|
| Can negative numbers be palindromes? | No, because of the sign. |
| Are 0 and single digits palindromes? | Yes. |
| May I convert to a string? | Simple baseline. The bonus question forbids it. |
| Is a larger integer type available? | Reversing all digits can overflow 32 bits. Reversing half of them cannot. |

## Key idea

Move digits from the end of `x` to a second number until the second number is at least as large as `x`. Now half of the digits have been reversed.

- Even number of digits: both halves must be equal.
- Odd number of digits: the reversed half has one more digit, the middle one. `reversed_half // 10` drops it.

## Approaches

Code: [`palindrome_number.py`](palindrome_number.py). Here d is the number of digits, which is about log₁₀(x).

| Approach | Time | Extra space | Overflow in 32 bits |
|---|---|---|---|
| `is_palindrome_string`: compare the text with its reverse | O(d) | O(d) | no |
| Reverse all digits, compare with the original | O(d) | O(1) | possible |
| `is_palindrome`: reverse the second half | O(d) | O(1) | no |

Reversing all digits of 2147483647 would give 7463847412, which is above the 32-bit limit. The reversed half has at most 6 digits, so it always fits.

## Pitfalls

- **Missing check for a last digit 0.** For 40 the loop ends with `x = 0` and `reversed_half = 4`. Then `4 // 10 == 0` would wrongly return `True`. A number that ends in 0 would have to start with 0, so only 0 itself is a palindrome.
- **Rejecting 0 by mistake.** The check must leave out `x = 0`.
- **Comparing with the changed `x`.** If all digits are reversed, keep a copy of the original, because the loop reduces `x` to 0.

## Follow-ups

- **How does this idea work for a linked list?** Find the middle, reverse the second half, and compare both halves.

## Mock interview

**Interviewer:** Given an integer, return true if it is a palindrome.

**Candidate:** Is it a signed 32-bit integer?

**Interviewer:** Yes.

**Candidate:** The minus sign appears only on the left, so negative numbers are not palindromes?

**Interviewer:** Correct.

**Candidate:** Then 0 and all single digits are palindromes. A number that ends in 0, such as 40, is not, because no number starts with 0. The only exception is 0 itself. May I convert the number to a string?

**Interviewer:** Tell me about that solution, then try it without a string.

**Candidate:** With a string I compare the text with its reverse. For d digits that is O(d) time and O(d) space. A 32-bit number has at most 10 digits. The minus sign is handled automatically, because `"-7"` reversed is `"7-"`.

Without a string, I can reverse the number. I take the last digit with modulo 10, append it to a second number, and divide x by 10. At the end I compare the second number with the original.

**Interviewer:** Any problem with that?

**Candidate:** Yes, overflow in languages with 32-bit integers. The largest value, 2147483647, reversed is about 7.4 billion, which does not fit. I could use a larger type, but there is a better way: I reverse only the second half.

I move digits from x to the second number until the second number is at least as large as x. Then I have reached the middle. With an even number of digits the two halves must be equal. With an odd number the reversed half also contains the middle digit, so I drop it with an integer division by 10.

**Interviewer:** Code it.

**Candidate:**

```python
def is_palindrome(x):
    # a last digit 0 would need a first digit 0
    if x < 0 or (x % 10 == 0 and x != 0):
        return False
    reversed_half = 0
    while x > reversed_half:
        x, digit = divmod(x, 10)
        reversed_half = reversed_half * 10 + digit
    # // 10 drops the middle digit
    return x == reversed_half or x == reversed_half // 10
```

**Interviewer:** Trace a few numbers.

**Candidate:** First 1331, with an even number of digits.

| step | x | reversed_half |
|---|---|---|
| start | 1331 | 0 |
| 1 | 133 | 1 |
| 2 | 13 | 13 |

The loop stops because x is not larger any more. Both are 13, so it is true.

Then 12321, with an odd number of digits.

| step | x | reversed_half |
|---|---|---|
| start | 12321 | 0 |
| 1 | 1232 | 1 |
| 2 | 123 | 12 |
| 3 | 12 | 123 |

123 // 10 is 12, which equals x, so it is true. The middle digit 3 does not matter.

For 245: after one step x is 24 and the half is 5. After two steps x is 2 and the half is 54. 2 is neither 54 nor 5, so it is false.

**Interviewer:** What does the first check do for 40?

**Candidate:** It returns false. Without it, the first step gives x = 4 and the half 0. The second step gives x = 0 and the half 4. Then 4 // 10 is 0, which equals x, and I would wrongly return true.

**Interviewer:** And for 0?

**Candidate:** 0 % 10 is 0, but the check leaves out x = 0. The loop does not run, because 0 is not larger than 0. Then 0 equals 0, so it is true.

**Interviewer:** Complexity?

**Candidate:** The loop handles about half of the digits, so the time is O(log x). For 10 digits it takes 5 or 6 steps. The space is O(1). The reversed half has at most 6 digits, so it cannot overflow.

**Interviewer:** Why a logarithm?

**Candidate:** Each step divides x by 10. The number of times I can do that before reaching 0 is the number of digits, which is the logarithm to base 10, rounded down, plus 1. It is the same reason why binary search is logarithmic, with 10 in place of 2.

**Interviewer:** How would you check for a palindrome in binary?

**Candidate:** I use the same algorithm with base 2.

```python
def is_binary_palindrome(x):
    if x < 0 or (x & 1 == 0 and x != 0):
        return False
    reversed_half = 0
    while x > reversed_half:
        reversed_half = (reversed_half << 1) | (x & 1)
        x >>= 1
    return x == reversed_half or x == reversed_half >> 1
```

For 5, which is 101 in binary, the first step gives x = 2 and the half 1. The second gives x = 1 and the half 2. 2 shifted right by one is 1, which equals x, so it is true. Even numbers other than 0 end in 0 and fail at once.

**Interviewer:** What if the number has a million digits?

**Candidate:** Then it is not a machine integer any more. It would come as a string or a list of digits. I would compare the first and last digit and move both pointers inward. That is O(n) time and O(1) extra space.

**Interviewer:** Good. Let us move on.
