"""Add Two Numbers: https://leetcode.com/problems/add-two-numbers/

Digits are stored in reverse order, so the head is the ones digit.
"""


class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


def add_two_numbers_convert(l1, l2):
    """Turn both lists into integers, add, and build a list. Relies on Python's
    unlimited integers."""
    def to_int(node):
        value, place = 0, 1
        while node:
            value += node.val * place
            place *= 10
            node = node.next
        return value

    total = to_int(l1) + to_int(l2)
    dummy = tail = ListNode()
    for digit in reversed(str(total)):
        tail.next = ListNode(int(digit))
        tail = tail.next
    return dummy.next


def add_two_numbers(l1, l2):
    """Add digit by digit with a carry.
    O(max(m, n)) time, O(1) space besides the output."""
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
