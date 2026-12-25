# 268. Missing Number
<!-- id: lc-268 | difficulty: Easy | related: lc-128, lc-217, lc-35, lc-169 -->

## Problem

A list holds n different integers from the range 0 to n. That range has n + 1 values, so exactly one is missing. Return it. [Full problem on LeetCode](https://leetcode.com/problems/missing-number/).

Example: `[4, 2, 0, 1]` has n = 4, and the missing value from 0 to 4 is 3.

Limits: 1 to 10⁴ numbers. A bonus question asks for O(n) time and O(1) extra space.

## Ask first

| Question | Why it matters |
|---|---|
| Are all values different and in 0 to n? | The sum and XOR solutions depend on it. |
| Is exactly one value missing? | With two missing, one equation is not enough. |
| Is the list sorted? | If it is, binary search finds the answer in O(log n). |
| May I change the input? | Allows sorting in place. |

## Key idea

We know which numbers should be there. Compare "all of 0 to n" with "what is there" through one total that does not depend on order.

- **Sum:** the full range adds up to $n(n+1)/2$. Subtract the actual sum, and the missing value remains.
- **XOR:** `x ^ x = 0` and `x ^ 0 = x`, in any order. XOR all of 0 to n with all list values. Every present value appears twice and cancels.

## Approaches

Code: [`missing_number.py`](missing_number.py)

| Function | Idea | Time | Extra space |
|---|---|---|---|
| `missing_number_brute` | Search the list for each candidate | O(n²) | O(1) |
| `missing_number_sort` | Sort, find the first index that differs from its value | O(n log n) | O(n) |
| `missing_number_set` | Look up each candidate in a set | O(n) average | O(n) |
| `missing_number_xor` | XOR all indices, n, and all values | O(n) | O(1) |
| `missing_number` | Expected sum minus actual sum | O(n) | O(1) |

The sum can overflow in languages with fixed-size integers when n is large. XOR never needs more bits than n itself. In Python, integers do not overflow, so both are safe.

## Pitfalls

- **Forgetting that n itself can be missing.** For `[0, 1, 2]` the answer is 3. In `missing_number_sort` this is the `return len(nums)` after the loop. In `missing_number_xor` it is the start value `len(nums)`.
- **Using `range(len(nums))` for the candidates.** The range has n + 1 values, so it must be `range(len(nums) + 1)`.
- **Using `/` instead of `//`.** `/` returns a float, and floats lose precision for large sums.

## Follow-ups

- **What if the numbers arrive as a stream?** Sum and XOR need one pass and one variable. Only n must be known at the end.

## Mock interview

**Interviewer:** You get a list with n different numbers from the range 0 to n. One number from that range is missing. Find it.

**Candidate:** So the range has n + 1 values and the list has n of them. For `[4, 2, 0, 1]`, n is 4, the range is 0 to 4, and 3 is missing.

**Interviewer:** Yes.

**Candidate:** All values are different and inside the range, and exactly one is missing?

**Interviewer:** Correct on all three.

**Candidate:** Is the list sorted?

**Interviewer:** No.

**Candidate:** How large is n, and is extra memory allowed?

**Interviewer:** Up to ten thousand. Start with anything, then try to use constant extra memory.

**Candidate:** The brute force goes through the candidates 0 to n and searches the list for each one. The first candidate that is not found is the answer. Each search is O(n), so it is O(n²) time and O(1) space.

**Interviewer:** How do you make it faster?

**Candidate:** I can sort the list. Without a gap, each value equals its index, so the first index that differs is the missing number. If all match, n is missing. That is O(n log n).

Or I put the values into a set and check the candidates there. That is O(n) time on average, but O(n) space.

**Interviewer:** And with constant space?

**Candidate:** I do not need to know which numbers are present, only the difference to the full range. The sum of 0 to n is n times n + 1, divided by 2. If I subtract the sum of the list, exactly the missing number remains. That is one pass and one variable.

**Interviewer:** Write it.

**Candidate:**

```python
def missing_number(nums):
    n = len(nums)
    return n * (n + 1) // 2 - sum(nums)
```

I use integer division. The product of two neighboring numbers is always even, so nothing is lost.

**Interviewer:** Run it on your example.

**Candidate:** For `[4, 2, 0, 1]`, n is 4. The expected sum is 4 × 5 / 2 = 10. The actual sum is 4 + 2 + 0 + 1 = 7. The difference is 3.

For `[0, 1, 2]`, n is 3, the expected sum is 6, the actual sum is 3, so 3 is missing. That is the case where the largest value is gone. For `[1]`, n is 1, the expected sum is 1, the actual sum is 1, so 0 is missing.

**Interviewer:** Complexity?

**Candidate:** O(n) time and O(1) extra space. I cannot be faster on an unsorted list, because an element that I do not read could be the one that decides the answer.

**Interviewer:** Could the sum cause trouble in another language?

**Candidate:** Yes. With 32-bit integers the product overflows once n is larger than about 46,000. I could use a wider type, or subtract as I go so the running value stays small. Another way is XOR, which never uses more bits than n has:

```python
def missing_number_xor(nums):
    result = len(nums)
    for i, num in enumerate(nums):
        result ^= i ^ num
    return result
```

XOR of a number with itself is 0, and the order does not matter. The indices give 0 to n - 1, and I start with n, so the full range is covered. Every number that is in the list appears twice and cancels. Only the missing one appears once.

**Interviewer:** Trace that version too.

**Candidate:** Again `[4, 2, 0, 1]`, starting with 4.

| i | num | result after |
|---|---|---|
| 0 | 4 | 4 ^ 0 ^ 4 = 0 |
| 1 | 2 | 0 ^ 1 ^ 2 = 3 |
| 2 | 0 | 3 ^ 2 ^ 0 = 1 |
| 3 | 1 | 1 ^ 3 ^ 1 = 3 |

It returns 3.

**Interviewer:** What if the list is already sorted?

**Candidate:** Then I can use binary search. Before the gap every value equals its index. After the gap every value is one larger. I look for the first index where they differ.

```python
def missing_number_sorted_input(nums):
    low, high = 0, len(nums)
    while low < high:
        mid = (low + high) // 2
        if nums[mid] == mid:
            low = mid + 1
        else:
            high = mid
    return low
```

For `[0, 1, 2, 4]`: mid is 2 and matches, so low becomes 3. Then mid is 3, the value is 4, so high becomes 3. I return 3. This takes O(log n). If nothing differs, low ends at n, which is the missing value.

**Interviewer:** Now two numbers are missing from the range.

**Candidate:** The sum difference gives me a + b. The two are different, so the smaller one is at most half of a + b, and the larger one is above that half. I compare the expected and actual sum of only the values up to the half. That gives the smaller one.

```python
def missing_two(nums):
    n = len(nums) + 1  # two values of 0..n are missing
    both = n * (n + 1) // 2 - sum(nums)
    half = both // 2
    small = half * (half + 1) // 2 - sum(num for num in nums if num <= half)
    return small, both - small
```

For `[0, 3, 1]`, n is 4 and the expected sum is 10. The actual sum is 4, so a + b is 6 and the half is 3. The values 0 to 3 should add up to 6, and the present ones add up to 4. So the smaller one is 2 and the other is 4. It is still O(n) time and O(1) space.

**Interviewer:** And if some values can appear twice?

**Candidate:** Then the sum and the XOR are no longer reliable, because a duplicate changes them. I would use a set with O(n) space. If I may change the list, I can use it as its own table of marks.

**Interviewer:** Good answer. We are done.
