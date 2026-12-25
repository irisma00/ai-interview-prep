import pytest
from group_anagrams import group_anagrams, group_anagrams_sorted_key


def normalize(groups):
    return sorted(sorted(group) for group in groups)


@pytest.mark.parametrize("solve", [group_anagrams, group_anagrams_sorted_key])
@pytest.mark.parametrize("words, expected", [
    (["listen", "silent", "cat", "act", "dog"], [["listen", "silent"], ["cat", "act"], ["dog"]]),
    (["", ""], [["", ""]]),
    (["a", "a"], [["a", "a"]]),
    (["aab", "abb"], [["aab"], ["abb"]]),
    ([], []),
])
def test_group_anagrams(solve, words, expected):
    assert normalize(solve(words)) == normalize(expected)
