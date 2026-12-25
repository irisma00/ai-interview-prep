# 2. Add Two Numbers
<!-- id: lc-2 | difficulty: Medium | related: lc-88, lc-9, lc-7 -->

## Problem

Two linked lists hold two non-negative integers, one digit per node, ones digit first. Return their sum as a list in the same format. Each list has 1 to 100 nodes. [Full problem on LeetCode](https://leetcode.com/problems/add-two-numbers/).

Example: `[7,5]` and `[6,4,9]` stand for 57 and 946. The sum is 1003, so the answer is `[3,0,0,1]`.

Code: [add_two_numbers.py](add_two_numbers.py)

## Ask first

| Question | Why it matters |
|---|---|
| Can the lists have different lengths? | Yes. The loop must handle one list ending early. |
| Is every value one digit, 0 to 9, and never negative? | Then a column adds up to at most 19, so the carry is 0 or 1. |
| How long can a list be? | 100 digits do not fit in a 64-bit integer. |
| Can a list be empty, or have leading zeros? | No, but the code below also handles an empty list. |
| New list, or change an input list? | A new list is simpler and has no side effects. |

## Key idea

The ones digits come first, which is the order used for adding by hand. Walk both lists together, add the two digits and the carry, write `total % 10`, and carry `total // 10`.

The length limit rules out the shortcut. A 64-bit integer holds about 19 digits, so turning a 100-digit list into a native integer overflows in Java, C++ or Go. Python integers have no fixed size, so the shortcut happens to work there.

## Approaches

| Approach | Function | Time | Extra space |
|---|---|---|---|
| Convert to integers, add, convert back | `add_two_numbers_convert` | O(m + n) integer operations | O(m + n) for the big integers |
| Add digit by digit with a carry | `add_two_numbers` | O(max(m, n)) | O(1) besides the output |

The second approach wins on correctness in every language, not on the growth rate at these sizes. For very long lists it also wins on time, because arithmetic on big integers is not constant time.

Two details carry the solution:

1. **`while l1 or l2 or carry`.** One condition covers different lengths and the last carry.
2. **The dummy head.** `dummy` stays at the front while `tail` moves. Every new node is attached the same way, and the answer starts at `dummy.next`.

| `total` | digit written, `total % 10` | carry, `total // 10` |
|---|---|---|
| 7 | 7 | 0 |
| 10 | 0 | 1 |
| 19 | 9 | 1 |

## Pitfalls

- Leaving `carry` out of the loop condition. `[5] + [5]` then gives `[0]` instead of `[0,1]`.
- Returning `dummy` instead of `dummy.next`, which adds a false leading node.
- Reading `l1.val` after `l1` has ended.
- Moving `dummy` itself, which loses the head of the result.

## Follow-ups

**How would you add k lists?** Keep one pointer per list and add all current digits. The carry can now be larger than 1, and the same loop still works.

## Mock interview

**Interviewer:** You get two numbers as linked lists, one digit per node, with the ones digit first. Return the sum in the same format.

**Candidate:** Let me check that I understand. The list `[7,5]` means 57. If I add `[6,4,9]`, which is 946, I get 1003, so I return `[3,0,0,1]`. Is that right?

**Interviewer:** Yes.

**Candidate:** So the two lists can have different lengths?

**Interviewer:** They can.

**Candidate:** Are the values always 0 to 9, and the numbers never negative?

**Interviewer:** Correct on both.

**Candidate:** Are there leading zeros, or empty lists?

**Interviewer:** No leading zeros except for the number 0 itself. Every list has at least one node.

**Candidate:** How long can the lists be?

**Interviewer:** Up to 100 nodes each.

**Candidate:** That matters. The direct idea is to turn each list into an integer, add them, and turn the sum back into a list. It is linear in the number of digits. But a 64-bit integer holds about 19 digits, so 100 digits overflow in most languages. It works in Python only because Python integers can grow.

**Interviewer:** Assume you cannot rely on that.

**Candidate:** Then I add column by column, as on paper. The ones digits come first, so I can walk both lists from the head. Two digits plus a carry are at most 9 + 9 + 1 = 19, so the carry is always 0 or 1. Should I return a new list?

**Interviewer:** Yes, a new list is fine. What is your plan for the loop?

**Candidate:** I start with a dummy node, so the first digit is not a special case. I loop while either list has nodes left or there is a carry. In each step I add the carry and whatever digits exist, write the last digit of the total to a new node, and keep the rest as the next carry.

**Interviewer:** Go ahead and code it.

**Candidate:**

```python
def add_two_numbers(l1, l2):
    dummy = tail = ListNode()
    carry = 0
    # the carry check adds a last digit, as in 5 + 5 = 10
    while l1 or l2 or carry:
        total = carry
        if l1:
            total += l1.val
            l1 = l1.next
        if l2:
            total += l2.val
            l2 = l2.next
        carry, digit = divmod(total, 10)
        tail.next = ListNode(digit)
        tail = tail.next
    return dummy.next
```

`divmod(total, 10)` gives the carry and the digit in one call. `dummy` never moves, so `dummy.next` is still the head at the end.

**Interviewer:** Run it on your example.

**Candidate:** `l1 = [7,5]` and `l2 = [6,4,9]`.

| Step | l1 digit | l2 digit | carry in | total | digit written | carry out |
|---|---|---|---|---|---|---|
| 1 | 7 | 6 | 0 | 13 | 3 | 1 |
| 2 | 5 | 4 | 1 | 10 | 0 | 1 |
| 3 | none | 9 | 1 | 10 | 0 | 1 |
| 4 | none | none | 1 | 1 | 1 | 0 |

The result is `[3,0,0,1]`, which is 1003. Step 4 runs only because of the carry in the loop condition.

**Interviewer:** What else would you test?

**Candidate:** `[0]` and `[0]` should give `[0]`. `[5]` and `[5]` should give `[0,1]`. A long list plus a one-digit list, such as 999 + 1, should carry all the way to a new digit.

**Interviewer:** What is the complexity?

**Candidate:** O(max(m, n)) time, one pass over the longer list. The output has at most max(m, n) + 1 nodes. Besides the output I use O(1) space.

**Interviewer:** Now suppose the digits come most significant first, and you may not change the input lists.

**Candidate:** Addition starts at the ones digit, which is now at the tail. I push each list onto a stack and pop from both. That gives the ones digits first. I put each new node in front of the result, so the output is most significant first too. That is O(m + n) time and O(m + n) space. This is [LeetCode 445](https://leetcode.com/problems/add-two-numbers-ii/).

```python
def add_forward(l1, l2):
    first, second = [], []
    while l1:
        first.append(l1.val)
        l1 = l1.next
    while l2:
        second.append(l2.val)
        l2 = l2.next
    head, carry = None, 0
    while first or second or carry:
        total = (carry + (first.pop() if first else 0)
                 + (second.pop() if second else 0))
        carry, digit = divmod(total, 10)
        head = ListNode(digit, head)
    return head
```

**Interviewer:** And if the numbers can be negative?

**Candidate:** I would first ask how the sign is stored. With equal signs I add as before and keep the sign. With different signs it is a subtraction. I compare the sizes, subtract the smaller from the larger with a borrow, and use the sign of the larger. At the end I remove leading zeros, and I return `[0]` if the two cancel.

**Interviewer:** What changes for hexadecimal digits?

**Candidate:** Only the 10 in `divmod` becomes 16. The carry is still 0 or 1 in any base, because `2 * (base - 1) + 1 < 2 * base`.
