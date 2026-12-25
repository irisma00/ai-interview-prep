import random

import pytest
from add_two_numbers import ListNode, add_two_numbers, add_two_numbers_convert


def build(number):
    dummy = tail = ListNode()
    for digit in reversed(str(number)):
        tail.next = ListNode(int(digit))
        tail = tail.next
    return dummy.next


def digits(node):
    out = []
    while node:
        out.append(node.val)
        node = node.next
    return out


@pytest.mark.parametrize("solve", [add_two_numbers, add_two_numbers_convert])
def test_add_two_numbers(solve):
    rng = random.Random(0)
    pairs = [(0, 0), (5, 5), (999, 1), (12, 3456)]
    pairs += [(rng.randint(0, 10**6), rng.randint(0, 10**4)) for _ in range(200)]
    for a, b in pairs:
        assert digits(solve(build(a), build(b))) == digits(build(a + b))
