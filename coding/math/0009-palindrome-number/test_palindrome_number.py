from palindrome_number import is_palindrome, is_palindrome_string


def test_examples():
    for x, expected in [(1331, True), (12321, True), (-7, False), (10, False), (0, True), (7, True)]:
        assert is_palindrome(x) is expected
        assert is_palindrome_string(x) is expected


def test_approaches_agree():
    for x in range(-100, 100_000):
        assert is_palindrome(x) == is_palindrome_string(x)
