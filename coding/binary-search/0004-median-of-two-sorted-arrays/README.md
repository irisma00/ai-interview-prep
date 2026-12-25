# 4. Median of Two Sorted Arrays
<!-- id: lc-4 | difficulty: Hard | related: lc-88, lc-35, lc-410 -->

## Problem

Given two sorted lists with m and n numbers, return the median of all numbers together. The solution should run in O(log(m + n)). [Full problem on LeetCode](https://leetcode.com/problems/median-of-two-sorted-arrays/).

Example: `[10, 20]` and `[1, 5, 9, 12]` give 9.5. Together they are 1, 5, 9, 10, 12, 20, and the two middle values are 9 and 10.

Limits: up to 1000 numbers per list, at least one number in total.

## Ask first

| Question | Why it matters |
|---|---|
| Can one list be empty? | Yes, but not both. |
| Can values repeat? | Yes. The comparisons must accept equal values. |
| What is the median for an even total? | The average of the two middle values, so the result is a float. |
| Is logarithmic time required? | Yes. With at most 2000 numbers a merge would be fast enough, so the limit asks for a technique, not for speed. |

## Key idea

Cut both lists into a left and a right part, so that the two left parts together hold half of all numbers. The cut is correct when every number on the left is at most every number on the right. Then the median depends only on the four numbers next to the cuts.

Because the lists are sorted, two comparisons are enough:

- `a_left <= b_right`
- `b_left <= a_right`

If `i` numbers of `a` are on the left, `b` must give `half - i`. So there is only one unknown, and it can be found by binary search.

```
a:              | 10 20        i = 0
b:   1  5  9    | 12           j = 3
     left half  | right half   median = (9 + 10) / 2
```

## Approaches

Code: [`median_of_two_sorted_arrays.py`](median_of_two_sorted_arrays.py)

| Function | Idea | Time | Extra space |
|---|---|---|---|
| `find_median_merge` | Merge, but only up to the middle | O(m + n) | O(1) |
| `find_median_kth` | Find the k-th smallest, drop about k / 2 numbers per step | O(log(m + n)) | O(1) |
| `find_median` | Binary search for the cut in the shorter list | O(log(min(m, n))) | O(1) |

**Details of `find_median`:**

- `half = (m + n + 1) // 2`. For an odd total the left half gets the extra number, so the median is the largest number on the left.
- For an even total it is the average of the largest on the left and the smallest on the right.
- If `a_left > b_right`, the cut in `a` is too far right, so `high = i - 1`. If `b_left > a_right`, it is too far left, so `low = i + 1`.
- A missing neighbor becomes minus or plus infinity, so an empty part never breaks a comparison.

**Why `find_median_kth` may drop numbers.** Compare the (k // 2)-th remaining number of each list. Take the smaller one. Fewer than k // 2 numbers of each list can stand before it in the merged order, so its rank is at most k - 1. It and everything before it in its list can be dropped, and k shrinks by their count.

## Pitfalls

- **Searching the longer list.** Then `half - i` can become negative or larger than the other list.
- **Mixing two conventions.** With `half = (total + 1) // 2` the odd median is the largest on the left. With `half = total // 2` it is the smallest on the right.
- **Using `<` where `<=` is needed.** Equal values on both sides of the cut are fine.
- **Setting `high = len(a) - 1`.** All of `a` can be on the left, so `i` must be able to reach `len(a)`.

## Follow-ups

- **What if the lists are not sorted?** Join them and use quickselect: O(m + n) on average.
- **What if the lists are on two machines?** Binary search sends only a few numbers per step, so about log(min(m, n)) messages are enough.

## Mock interview

**Interviewer:** You get two sorted lists. Return the median of both lists combined.

**Candidate:** Can one of the lists be empty?

**Interviewer:** One of them, but not both.

**Candidate:** Are they sorted in ascending order, and can values repeat?

**Interviewer:** Ascending, and yes, values can repeat.

**Candidate:** If the total count is even, the median is the average of the two middle values, so I return a float?

**Interviewer:** Yes.

**Candidate:** How long are the lists?

**Interviewer:** Up to a thousand numbers each. I would like O(log(m + n)) time.

**Candidate:** With two thousand numbers, a linear merge would be instant. So the bound is about the technique. I will still start with the merge as a baseline.

Both lists are sorted, so I can walk through them with two pointers, as in merge sort. I do not have to store the merged list. I stop at the middle and remember the last two values. That is O(m + n) time and O(1) space.

**Interviewer:** Correct, but linear.

**Candidate:** Right. To be faster, I must not touch every number. I only need to know where the middle is.

Imagine a cut in each list. The left parts together hold half of all numbers. If every number on the left is at most every number on the right, the median is right at the cut. For an even total it is the average of the largest number on the left and the smallest on the right. For an odd total I give the extra number to the left, and the median is the largest on the left.

**Interviewer:** How do you find the cuts?

**Candidate:** I only choose the cut in one list. If i numbers of the first list are on the left, the second list must provide half minus i. So I can binary search for i. I search in the shorter list, which takes O(log(min(m, n))) steps. It also keeps the second cut inside its list.

**Interviewer:** How do you know which way to go?

**Candidate:** Inside each list the order is already right. So I only compare across the lists. If the last left number of `a` is larger than the first right number of `b`, I took too many from `a`, and I go left. If the last left number of `b` is larger than the first right number of `a`, I took too few, and I go right. Otherwise the cut is correct.

**Interviewer:** Code it.

**Candidate:**

```python
def find_median(a, b):
    if len(a) > len(b):
        a, b = b, a
    half = (len(a) + len(b) + 1) // 2  # size of the left half
    low, high = 0, len(a)
    while low <= high:
        i = (low + high) // 2  # elements of a in the left half
        j = half - i
        a_left = a[i - 1] if i > 0 else float("-inf")
        a_right = a[i] if i < len(a) else float("inf")
        b_left = b[j - 1] if j > 0 else float("-inf")
        b_right = b[j] if j < len(b) else float("inf")
        if a_left > b_right:
            high = i - 1
        elif b_left > a_right:
            low = i + 1
        elif (len(a) + len(b)) % 2:
            return float(max(a_left, b_left))
        else:
            return (max(a_left, b_left) + min(a_right, b_right)) / 2
    raise ValueError("inputs must be sorted and not both empty")
```

`i` is a count, not a position. So the last left number of `a` is `a[i - 1]`, and the first right number is `a[i]`.

**Interviewer:** Why the infinities?

**Candidate:** A cut can be at the very beginning or end of a list, so one side can be empty. If there is no left number, it must never be too large, so I use minus infinity. If there is no right number, it must never be too small, so I use plus infinity. Then the comparisons need no special cases.

**Interviewer:** Walk through an example.

**Candidate:** `a = [10, 20]` and `b = [1, 5, 9, 12]`. The total is 6, so half is 3.

| low, high | i | j | a_left, a_right | b_left, b_right | decision |
|---|---|---|---|---|---|
| 0, 2 | 1 | 2 | 10, 20 | 5, 9 | 10 > 9, go left: high = 0 |
| 0, 0 | 0 | 3 | -inf, 10 | 9, 12 | correct cut |

The total is even. The largest on the left is 9, and the smallest on the right is 10. The median is 9.5. The merged list 1, 5, 9, 10, 12, 20 confirms it.

**Interviewer:** And an odd total?

**Candidate:** `[4]` and `[1, 6]`. The total is 3 and half is 2. First i is 0 and j is 2. The last left number of `b` is 6, and the first right number of `a` is 4, so 6 > 4 and I go right. Then i is 1 and j is 1. The left side is 4 and 1, the right side is 6. The median is the largest on the left, which is 4.

**Interviewer:** Which edge cases worry you?

**Candidate:** One empty list: `a` is empty after the swap, i is 0, and the infinities cover it. For `[]` and `[7]` I get 7. Very different lengths are fine, because I search the shorter list. Equal values are fine, because the cut is rejected only for strictly larger values. If all numbers of one list are smaller than the other list, the cut lies at an end of the shorter list.

**Interviewer:** What is the complexity?

**Candidate:** O(log(min(m, n))) time, because each step halves the range in the shorter list. O(1) space.

**Interviewer:** Do you know another logarithmic solution?

**Candidate:** Yes. The median is the k-th smallest number, or the average of two neighbors. To find the k-th smallest, I compare the numbers at distance k // 2 in both lists. The smaller one, and everything before it in its list, cannot come after the k-th smallest. I drop them and reduce k by that count. When k is 1, the answer is the smaller of the two first numbers. That takes O(log(m + n)) steps. It is easier to extend to any k, but the bound is slightly weaker. The cut version can also find the k-th smallest: I set `half = k` and limit `i` so that `j` stays inside the second list.

**Interviewer:** What if there are k sorted lists?

**Candidate:** The cut trick does not carry over directly. It works because one cut fixes the other, and that needs exactly two lists. I would merge with a heap that holds the first number of each list, and stop at the middle. That is O(N log k) for N numbers in total. If the values are integers in a known range, I could also binary search on the value, and count in each list how many numbers are not larger.

**Interviewer:** That is what I was looking for.
