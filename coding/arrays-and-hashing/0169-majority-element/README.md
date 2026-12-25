# 169. Majority Element
<!-- id: lc-169 | difficulty: Easy | related: lc-347, lc-217, lc-268 -->

## Problem

Given a list of n integers, return the value that appears more than n // 2 times. Such a value always exists. [Full problem on LeetCode](https://leetcode.com/problems/majority-element/).

Example: `[4, 9, 9, 4, 9]` gives 9, because it appears 3 times and 3 > 5 // 2.

Limits: 1 to 5 × 10⁴ numbers, values between -10⁹ and 10⁹. A bonus question asks for O(n) time and O(1) space.

## Ask first

| Question | Why it matters |
|---|---|
| Does a majority always exist? | Yes. If not, voting needs a second pass to check its answer. |
| Strictly more than half? | Yes, so there is at most one answer. With "at least half", `[1, 1, 2, 2]` would have two. |
| May I change the input? | Decides whether sorting in place is allowed. |
| What is the value range? | Too large for an array of counters, so count with a hash map. |

## Key idea

Remove two **different** values from the list. The majority value stays the majority:

- If neither of them is the majority value, its count stays and the list gets shorter.
- If one of them is, its count drops from more than n / 2 to more than n / 2 - 1 = (n - 2) / 2, which is still more than half of the rest.

Boyer-Moore voting does this in one pass. It keeps a candidate and a number of votes. An equal value adds a vote. A different value cancels one. At zero votes the next value becomes the candidate.

## Approaches

Code: [`majority_element.py`](majority_element.py)

| Function | Idea | Time | Extra space |
|---|---|---|---|
| `majority_element_brute` | Count each value with a full scan | O(n²) | O(1) |
| `majority_element_counts` | Count in a hash map, stop above n // 2 | O(n) average | O(n) |
| `majority_element_sort` | Return the middle of the sorted list | O(n log n) | O(n) |
| `majority_element` | Boyer-Moore voting | O(n) | O(1) |

**Why the middle works after sorting.** Equal values form one block. A block longer than half of the list always covers index n // 2.

**Why voting works.** Cut the list each time the votes reach zero.

1. In each finished part, the candidate fills exactly half. So the true majority value m fills at most half.
2. m has more than half of the whole list, so it also has more than half of what remains after the part is removed.
3. By repetition, m is the majority of the last part.
4. In the last part the candidate never changes and ends with more matches than mismatches. So it is the majority there, and it equals m.

Two more ideas: pick a random element and count it, which needs fewer than 2 tries on average, or take a vote for each of the 32 bits.

## Pitfalls

- **Trusting the vote without a guarantee.** For `[1, 2, 3]` voting returns 3. Count the candidate in a second pass.
- **Reading the final votes as a count.** In the example the votes end at 1, but 9 appears 3 times.
- **Using voting for the most frequent value.** In `[1, 1, 2, 3, 4]` the most frequent value is 1, but voting returns 4. It only works for more than half.
- **Calling `nums.count(x)` inside a loop.** Each call is O(n).

## Mock interview

**Interviewer:** Given a list of n integers, return the majority element: the one that appears more than n // 2 times.

**Candidate:** So I return the value, not its position. In `[4, 9, 9, 4, 9]` the 9 appears 3 times out of 5, and 3 is more than 2, so the answer is 9. Is a majority element guaranteed?

**Interviewer:** Yes, for now.

**Candidate:** Can the list be empty?

**Interviewer:** No. It has between 1 and 50,000 elements.

**Candidate:** What is the range of the values?

**Interviewer:** Minus one billion to one billion.

**Candidate:** May I change the input?

**Interviewer:** Please do not.

**Candidate:** Since the majority has strictly more than half, there can be only one. The simple solution takes each element and counts it with a full scan. That is O(n²) time, more than a billion steps in the worst case, and O(1) space. It is correct but too slow.

**Interviewer:** What is better?

**Candidate:** I count in a hash map and return as soon as one count is above n // 2. That is O(n) time on average and O(n) space. The range is too large for an array of counters.

**Interviewer:** Can you use less space?

**Candidate:** If I sort, the majority value forms one block longer than half of the list, so it covers the middle. I return the element at index n // 2. That is O(n log n), and since I may not change the input, the copy still costs O(n) space.

**Interviewer:** Can you get O(n) time and O(1) space?

**Candidate:** Let me think about what does not destroy a majority. If I remove two different values, the majority stays. If neither is the majority value, it only gets stronger. If one is, its count was more than n / 2 and is now more than n / 2 minus 1, which is half of the n minus 2 that remain.

So I can cancel pairs of different values, and what survives must be the majority. In one pass, I keep a candidate and a number of votes. An equal value adds a vote. A different value cancels one. When the votes are zero, everything so far has cancelled out, and the next value becomes the candidate. This is known as Boyer-Moore voting.

**Interviewer:** Code it.

**Candidate:**

```python
def majority_element(nums):
    candidate, votes = None, 0
    for num in nums:
        if votes == 0:
            candidate = num
        votes += 1 if num == candidate else -1
    return candidate
```

At the first element the votes are zero, so `None` is replaced at once.

**Interviewer:** Show me a run.

**Candidate:** `[4, 9, 9, 4, 9]`.

| num | votes before | action | candidate | votes after |
|---|---|---|---|---|
| 4 | 0 | new candidate | 4 | 1 |
| 9 | 1 | cancels a vote | 4 | 0 |
| 9 | 0 | new candidate | 9 | 1 |
| 4 | 1 | cancels a vote | 9 | 0 |
| 9 | 0 | new candidate | 9 | 1 |

It returns 9.

**Interviewer:** Is the final number of votes the count of the majority?

**Candidate:** No. It is only what is left after cancelling. Here it is 1, but 9 appears three times.

**Interviewer:** You argued about removing pairs. Why is this particular order correct?

**Candidate:** I cut the list wherever the votes reach zero. In each finished part, the candidate makes up exactly half. So the true majority makes up at most half of that part. If I drop the part, the majority still has more than half of the rest. By repeating this, it is the majority of the last part. In the last part the candidate does not change and has more matches than mismatches, so it is the majority of that part. There can be only one, so the candidate is the answer.

**Interviewer:** Complexity?

**Candidate:** One pass, so O(n) time, and two variables, so O(1) space.

**Interviewer:** What would you test?

**Candidate:** One element, `[4]`. All elements equal. A majority at the end, `[1, 2, 3, 9, 9, 9, 9]`, where the candidate changes several times and ends at 9. A majority that wins by one, like `[1, 2, 1, 2, 1]`. Negative values, which are fine because I only compare for equality.

**Interviewer:** Now there may be no majority.

**Candidate:** Voting always returns something. For `[1, 2, 3]` it returns 3. So I add a second pass that counts the candidate:

```python
def majority_or_none(nums):
    candidate = majority_element(nums)
    return candidate if nums.count(candidate) > len(nums) // 2 else None
```

It is still O(n) time and O(1) space.

**Interviewer:** What about all values that appear more than n / 3 times?

**Candidate:** There can be at most two, because three of them would need more than n places. So I keep two candidates with two counters. A value that matches neither, while both counters are above zero, cancels one vote from each. That removes three different values at once. At the end I verify both.

```python
def more_than_a_third(nums):
    first = second = None
    votes1 = votes2 = 0
    for num in nums:
        if num == first:
            votes1 += 1
        elif num == second:
            votes2 += 1
        elif votes1 == 0:
            first, votes1 = num, 1
        elif votes2 == 0:
            second, votes2 = num, 1
        else:
            votes1 -= 1
            votes2 -= 1
    return [c for c in (first, second)
            if c is not None and nums.count(c) > len(nums) // 3]
```

I compare with both candidates before I look for a free slot. Otherwise one value could fill both slots. For more than n / k, the same idea needs k - 1 counters. That is the Misra-Gries algorithm.

**Interviewer:** Last question. The data is split across many machines.

**Candidate:** Each machine runs the voting on its part and sends its candidate and votes. To merge two results: if the candidates are equal, I add the votes. If not, the smaller number cancels against the larger one, and the larger candidate stays with the difference. That is the same cancelling argument. If a majority is not guaranteed, a second round counts the final candidate on every machine.

**Interviewer:** Excellent, thank you.
