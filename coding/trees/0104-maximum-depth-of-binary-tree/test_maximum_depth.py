import pytest
from maximum_depth import TreeNode as N
from maximum_depth import max_depth, max_depth_bfs, max_depth_stack


@pytest.mark.parametrize("solve", [max_depth, max_depth_bfs, max_depth_stack])
def test_examples(solve):
    assert solve(None) == 0
    assert solve(N(1)) == 1
    assert solve(N(1, N(2, N(3)), N(4))) == 3
    assert solve(N(1, None, N(2, None, N(3, None, N(4))))) == 4


@pytest.mark.parametrize("solve", [max_depth_bfs, max_depth_stack])
def test_deep_tree(solve):
    root = None
    for _ in range(20_000):
        root = N(0, root)
    assert solve(root) == 20_000
    while root:  # take the chain apart so that freeing it is not recursive
        root = root.left
