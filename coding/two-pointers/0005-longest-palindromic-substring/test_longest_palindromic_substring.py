import random

import pytest
from longest_palindromic_substring import (
    longest_palindrome,
    longest_palindrome_brute,
    longest_palindrome_dp,
    longest_palindrome_manacher,
)

FAST = [longest_palindrome, longest_palindrome_dp, longest_palindrome_manacher]


@pytest.mark.parametrize("solve", FAST + [longest_palindrome_brute])
@pytest.mark.parametrize("s, expected", [
    ("xracecary", "racecar"), ("abba", "abba"), ("z", "z"), ("aaaa", "aaaa"), ("xnoony", "noon"),
])
def test_examples(solve, s, expected):
    assert solve(s) == expected


@pytest.mark.parametrize("solve", FAST)
def test_random(solve):
    rng = random.Random(0)
    for _ in range(300):
        s = "".join(rng.choices("abc", k=rng.randint(1, 12)))
        answer = solve(s)
        assert answer in s and answer == answer[::-1]  # several answers can tie
        assert len(answer) == len(longest_palindrome_brute(s))
