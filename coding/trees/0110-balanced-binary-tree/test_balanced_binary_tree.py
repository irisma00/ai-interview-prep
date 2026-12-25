import random

import pytest
from balanced_binary_tree import TreeNode as N
from balanced_binary_tree import is_balanced, is_balanced_top_down


@pytest.mark.parametrize("solve", [is_balanced, is_balanced_top_down])
def test_examples(solve):
    assert solve(None)
    assert solve(N(1, N(2), N(3, N(4))))
    assert not solve(N(1, N(2, N(3))))
    # both sides of the root have height 3, but each child is unbalanced
    assert not solve(N(1, N(2, N(3, N(4))), N(2, None, N(3, None, N(4)))))


def random_tree(rng, size):
    if size == 0:
        return None
    left = rng.randint(0, size - 1)
    return N(0, random_tree(rng, left), random_tree(rng, size - 1 - left))


def test_approaches_agree():
    rng = random.Random(0)
    for _ in range(500):
        tree = random_tree(rng, rng.randint(0, 10))
        assert is_balanced(tree) == is_balanced_top_down(tree)
