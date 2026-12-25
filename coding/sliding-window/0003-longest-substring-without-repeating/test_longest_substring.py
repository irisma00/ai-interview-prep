import random

import pytest
from longest_substring import length_of_longest_substring, length_of_longest_substring_brute


@pytest.mark.parametrize("solve", [length_of_longest_substring, length_of_longest_substring_brute])
@pytest.mark.parametrize("s, expected", [
    ("", 0), ("a", 1), ("zzzz", 1), ("abba", 2), ("xyzxyz", 3), ("dvdf", 3), ("a b!a", 4),
])
def test_examples(solve, s, expected):
    assert solve(s) == expected


def test_matches_brute_force():
    rng = random.Random(0)
    for _ in range(300):
        s = "".join(rng.choices("abcd", k=rng.randint(0, 12)))
        assert length_of_longest_substring(s) == length_of_longest_substring_brute(s)
