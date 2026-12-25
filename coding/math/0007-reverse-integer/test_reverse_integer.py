import random

import pytest
from reverse_integer import INT_MAX, INT_MIN, reverse, reverse_string


@pytest.mark.parametrize("solve", [reverse, reverse_string])
@pytest.mark.parametrize("x, expected", [
    (4815, 5184), (-72, -27), (900, 9), (0, 0), (INT_MAX, 0), (INT_MIN, 0),
    (1463847412, 2147483641), (-1463847412, -2147483641), (1999999999, 0),
])
def test_examples(solve, x, expected):
    assert solve(x) == expected


def test_approaches_agree():
    rng = random.Random(0)
    for _ in range(5000):
        x = rng.randint(INT_MIN, INT_MAX)
        assert reverse(x) == reverse_string(x)
