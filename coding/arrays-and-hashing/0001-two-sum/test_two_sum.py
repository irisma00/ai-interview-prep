import pytest
from two_sum import two_sum, two_sum_brute, two_sum_sorted


@pytest.mark.parametrize("solve", [two_sum, two_sum_brute, two_sum_sorted])
@pytest.mark.parametrize("nums, target, expected", [
    ([4, 9, 1, 6], 10, [0, 3]),
    ([5, 4, 6], 10, [1, 2]),
    ([5, 5], 10, [0, 1]),
    ([-3, 8, 3, 1], 0, [0, 2]),
    ([1, 2], 9, []),
    ([5], 10, []),
])
def test_two_sum(solve, nums, target, expected):
    if nums == [4, 9, 1, 6]:
        # two valid pairs (4+6 and 9+1): accept either
        i, j = solve(nums, target)
        assert i != j and nums[i] + nums[j] == target
    else:
        assert solve(nums, target) == expected
