"""Maximum Depth of Binary Tree:
https://leetcode.com/problems/maximum-depth-of-binary-tree/

n = number of nodes, h = height, w = widest level.
"""
from collections import deque


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def max_depth(root):
    """Recursive DFS: one more than the deeper child. O(n) time, O(h) space."""
    if root is None:
        return 0
    return 1 + max(max_depth(root.left), max_depth(root.right))


def max_depth_bfs(root):
    """Count the levels. O(n) time, O(w) space."""
    queue = deque([root] if root else [])
    depth = 0
    while queue:
        depth += 1
        for _ in range(len(queue)):  # exactly the nodes of this level
            node = queue.popleft()
            queue.extend(child for child in (node.left, node.right) if child)
    return depth


def max_depth_stack(root):
    """DFS with an explicit stack, so a deep tree cannot hit the recursion
    limit. O(n) time, O(h) space."""
    stack = [(root, 1)] if root else []
    best = 0
    while stack:
        node, depth = stack.pop()
        best = max(best, depth)
        stack.extend((child, depth + 1)
                     for child in (node.left, node.right) if child)
    return best
