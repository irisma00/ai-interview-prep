import pytest
from roman_to_integer import roman_to_int, roman_to_int_expand


def to_roman(n):
    out = ""
    for value, symbol in [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
                          (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]:
        while n >= value:
            out += symbol
            n -= value
    return out


@pytest.mark.parametrize("solve", [roman_to_int, roman_to_int_expand])
def test_every_value(solve):
    for n in range(1, 4000):
        assert solve(to_roman(n)) == n
