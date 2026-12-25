import random

import pytest
from validate_bst import TreeNode, is_valid_bst, is_valid_bst_brute, is_valid_bst_inorder

ALL = [is_valid_bst, is_valid_bst_brute, is_valid_bst_inorder]
N = TreeNode


@pytest.mark.parametrize("solve", ALL)
def test_examples(solve):
    assert solve(None)
    assert solve(N(5, N(3), N(8)))
    assert not solve(N(2, N(2)))  # equal values are not allowed
    assert not solve(N(5, N(3), N(8, N(4), N(9))))  # 4 is fine for its parent but not for the root


def random_tree(rng, size):
    if size == 0:
        return None
    left = rng.randint(0, size - 1)
    return N(rng.randint(0, 6), random_tree(rng, left), random_tree(rng, size - 1 - left))


def test_approaches_agree():
    rng = random.Random(0)
    results = set()
    for _ in range(1000):
        tree = random_tree(rng, rng.randint(1, 5))
        answers = {solve(tree) for solve in ALL}
        assert len(answers) == 1
        results |= answers
    assert results == {True, False}
