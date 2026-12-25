import pytest
from valid_anagram import is_anagram, is_anagram_brute, is_anagram_counter, is_anagram_sort


@pytest.mark.parametrize("solve", [is_anagram, is_anagram_brute, is_anagram_counter, is_anagram_sort])
@pytest.mark.parametrize("s, t, expected", [
    ("listen", "silent", True),
    ("aab", "abb", False),
    ("ab", "a", False),
    ("a", "a", True),
    ("", "", True),
])
def test_is_anagram(solve, s, t, expected):
    assert solve(s, t) is expected
