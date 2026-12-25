import bisect
import random

import numpy as np
import pytest

import general_patterns as gp


def test_top_words():
    assert gp.top_words("Red, blue. Red! Green? blue (red)", 2) == [("red", 3), ("blue", 2)]
    assert gp.top_words("b a c", 2) == [("a", 1), ("b", 1)]
    assert gp.top_words("one", 5) == [("one", 1)]
    assert gp.top_words("", 3) == gp.top_words("one two", 0) == []


@pytest.mark.parametrize("text, expected", [
    ("", None), ("no brackets", None), ("()[]{}", None), ("{[()()]}", None),
    ("(]", 1), ("([)]", 2), ("(", 0), (")(", 0), ("()((", 2),
])
def test_brackets(text, expected):
    assert gp.bracket_error(text) == expected
    assert gp.is_balanced(text) is (expected is None)


def test_find_first_matches_a_scan():
    rng = random.Random(10)
    for n in range(25):
        values = sorted(rng.randint(0, 12) for _ in range(n))
        for target in range(-1, 14):
            assert gp.find_first(values, target) == (values.index(target) if target in values else -1)
            count = bisect.bisect_right(values, target) - bisect.bisect_left(values, target)
            assert count == values.count(target)


def test_matrices_match_numpy():
    left, right = [[1, 2, 3], [4, 5, 6]], [[1, 0, 2, -1], [3, 1, 0, 2], [0, 5, 1, 1]]
    assert gp.matmul(left, right) == (np.array(left) @ np.array(right)).tolist()
    assert gp.matmul(left, [[1, 0, 0], [0, 1, 0], [0, 0, 1]]) == left
    assert gp.transpose(right) == np.array(right).T.tolist()
    assert gp.transpose([]) == []


@pytest.mark.parametrize("left, right", [([[1, 2]], [[1, 2]]), ([], [[1]]), ([[1]], []), ([[1, 2], [3]], [[1], [2]])])
def test_shape_mismatch(left, right):
    with pytest.raises(ValueError):
        gp.matmul(left, right)
