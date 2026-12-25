from itertools import product

import pytest
from letter_combinations import PHONE, letter_combinations, letter_combinations_iterative


@pytest.mark.parametrize("solve", [letter_combinations, letter_combinations_iterative])
@pytest.mark.parametrize("digits", ["", "7", "58", "79", "2468"])
def test_letter_combinations(solve, digits):
    expected = ["".join(p) for p in product(*(PHONE[d] for d in digits))] if digits else []
    assert sorted(solve(digits)) == expected
