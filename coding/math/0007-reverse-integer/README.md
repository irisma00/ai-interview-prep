# 7. Reverse Integer
<!-- id: lc-7 | difficulty: Medium | related: lc-9, lc-2, lc-13 -->

## Problem

Reverse the digits of a signed 32-bit integer and keep the sign. Return 0 if the result does not fit in 32 bits, that is, outside -2³¹ to 2³¹ - 1. Assume that 64-bit integers are not available. [Full problem on LeetCode](https://leetcode.com/problems/reverse-integer/).

Examples:

| Input | Output | Note |
|---|---|---|
| 4815 | 5184 | |
| -72 | -27 | the sign stays |
| 900 | 9 | leading zeros disappear |
| 1463847412 | 2147483641 | just fits |
| 1999999999 | 0 | 9999999991 is too large |

## Ask first

| Question | Why it matters |
|---|---|
| Does "no 64-bit" mean I cannot compute first and check later? | Yes. The check must come before the step that could overflow. |
| Return 0 on overflow, or the nearest limit? | 0. |
| Is a string conversion allowed? | It works as a baseline. The arithmetic version is expected. |
| Which language? | `%` on negative numbers differs, and Python integers never overflow. |

## Key idea

Take digits from the end of `x` and append them to the result:

- take: `digit = x % 10`, `x = x // 10`
- append: `result = result * 10 + digit`

Before appending, check that the new value will fit. The test `result * 10 + digit > limit` could itself overflow, so rearrange it:

$$result > \lfloor (limit - digit) / 10 \rfloor$$

All values in this form stay small.

## Approaches

Code: [`reverse_integer.py`](reverse_integer.py). Here d is the number of digits, at most 10.

| Function | Idea | Time | Extra space |
|---|---|---|---|
| `reverse_string` | Reverse the text, then check the range | O(d) | O(d) |
| `reverse` | Move digits one by one, check before each step | O(d) | O(1) |

`reverse_string` builds a value that may be larger than 32 bits, so it breaks the rule of the problem. It is useful for tests.

The invariant of `reverse`: `result` holds the reversed digits taken so far, and it always fits.

The range is not symmetric. The limit for the absolute value is 2³¹ - 1 for positive numbers and 2³¹ for negative ones.

## Pitfalls

- **Checking after the multiplication.** In C++ signed overflow is undefined behavior. In Java the value wraps around without an error. In both cases the check comes too late.
- **`%` on negative numbers.** In Python `-72 % 10` is 8 and `-72 // 10` is -8. In C++ and Java `-72 % 10` is -2. The Python code removes the sign first.
- **`abs` of the smallest number.** In a 32-bit type, `abs(-2147483648)` overflows. In C++ or Java, keep the sign and work with negative digits.

## Follow-ups

- **Where else does this check appear?** In parsing a string to an integer, where each new digit can also pass the limit.

## Mock interview

**Interviewer:** Given a signed 32-bit integer, return it with its digits reversed. If the result does not fit in 32 bits, return 0. You cannot use 64-bit integers.

**Candidate:** The sign stays, so -72 becomes -27?

**Interviewer:** Yes.

**Candidate:** And 900 becomes 9, because leading zeros disappear?

**Interviewer:** Correct.

**Candidate:** "No 64-bit" means that I cannot build the full result in a larger type and compare it afterwards. I have to detect the overflow before it happens.

**Interviewer:** Exactly.

**Candidate:** Is Python fine? Its integers have no size limit, so I would treat the limit as a rule: the result never goes past the 32-bit range.

**Interviewer:** That is fine.

**Candidate:** The simplest version turns the number into text, reverses it, turns it back, and checks the range. That is O(d) time and space for d digits. But it creates a number that may be too large, so it breaks the rule. I could compare the text with the text of the limit, but I prefer arithmetic.

**Interviewer:** Go on.

**Candidate:** I take the last digit with modulo 10 and remove it with integer division. Then I append it: result times 10 plus the digit. I repeat until no digits are left.

The important part is the check. I must not compute result times 10 plus digit if it could pass the limit. So I rearrange. The new value is too large exactly when result is greater than limit minus digit, divided by 10, rounded down. Rounding down is correct because result is an integer.

**Interviewer:** What is the limit?

**Candidate:** For positive numbers 2³¹ - 1. For negative numbers the absolute value may be one larger, 2³¹, because the range is not symmetric.

**Interviewer:** Write the code.

**Candidate:**

```python
INT_MIN, INT_MAX = -2**31, 2**31 - 1


def reverse(x):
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
```

**Interviewer:** Why do you remove the sign?

**Candidate:** In Python, modulo follows floor division. So -72 % 10 is 8, not -2. With the absolute value the digits are right, and I put the sign back at the end.

**Interviewer:** Trace a normal case and an overflow.

**Candidate:** For 4815:

| digit | x after | result |
|---|---|---|
| 5 | 481 | 5 |
| 1 | 48 | 51 |
| 8 | 4 | 518 |
| 4 | 0 | 5184 |

For 900 the first two digits are 0, so the result stays 0, and then it becomes 9.

For 1999999999, after nine digits the result is 999999999. The next digit is 1. The bound is 2147483646 // 10 = 214748364. The result is larger, so I return 0 before the multiplication.

And a case that just fits: 1463847412. After nine digits the result is 214748364, and the next digit is 1. The bound is again 214748364. The result is not larger, so I append and get 2147483641.

**Interviewer:** What about the smallest input, -2147483648?

**Candidate:** The digits are 8, 4, 6 and so on. After nine digits the result is 846384741, which is above the bound, so I return 0. In Python `abs` is no problem here. In C++ or Java it would be: +2147483648 does not fit in 32 bits.

**Interviewer:** Complexity?

**Candidate:** One step per digit, so O(log x), and at most 10 steps for 32 bits. The space is O(1).

**Interviewer:** How would you write it in C++?

**Candidate:** There, modulo and division round toward zero, so -72 % 10 is -2. The digits of a negative number come out negative, and I do not need the sign or `abs`.

```cpp
int reverse(int x) {
    int result = 0;
    while (x != 0) {
        int digit = x % 10;
        x /= 10;
        if (result > INT_MAX / 10 || (result == INT_MAX / 10 && digit > 7)) return 0;
        if (result < INT_MIN / 10 || (result == INT_MIN / 10 && digit < -8)) return 0;
        result = result * 10 + digit;
    }
    return result;
}
```

`INT_MAX` ends in 7 and `INT_MIN` ends in 8, which gives the two digit checks.

**Interviewer:** Are those digit checks ever needed?

**Candidate:** No, not for this input. If the result is 214748364 before the last step, then x had ten digits, and the last digit I append is its first digit. A 32-bit number with ten digits starts with 1 or 2. That is never above 7. I would keep the check, because it makes the condition complete, and it stays correct if the input type gets wider.

**Interviewer:** Some people compute the new value first and then check whether undoing it gives the old value.

**Candidate:** That works in Java: I compute the new value and check that `(next - digit) / 10` equals the old one. It is safe there, because overflow wraps around in a defined way. In C++, signed overflow is undefined behavior. The compiler may assume that it never happens and remove the check. So I prefer to check before the step.

**Interviewer:** Last one. How would you check whether a number is a palindrome, without a string?

**Candidate:** With the same digit steps, but I reverse only the second half. Negative numbers are not palindromes, and neither are numbers that end in 0, except 0 itself. I move digits from x to the reversed half until the reversed half is at least as large as x. Then I compare the two halves. For an odd number of digits I drop the middle digit first. Since I reverse only half, there is no overflow.

**Interviewer:** Great, thank you.
