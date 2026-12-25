import pytest
from number_of_islands import num_islands, num_islands_sink


@pytest.mark.parametrize("solve", [num_islands, num_islands_sink])
@pytest.mark.parametrize("rows, expected", [
    (["110", "010", "001"], 2),
    (["000"], 0),
    (["1"], 1),
    (["101", "010", "101"], 5),  # diagonal cells do not connect
    (["111", "101", "111"], 1),
    ([], 0),
])
def test_examples(solve, rows, expected):
    assert solve([list(row) for row in rows]) == expected


def test_input_is_unchanged():
    grid = [["1", "1"], ["0", "1"]]
    num_islands(grid)
    assert grid == [["1", "1"], ["0", "1"]]
