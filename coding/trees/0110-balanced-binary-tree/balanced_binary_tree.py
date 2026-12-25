"""Balanced Binary Tree: https://leetcode.com/problems/balanced-binary-tree/

n = number of nodes, h = height of the tree.
"""


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def is_balanced_top_down(root):
    """Measure both heights at every node.
    O(n log n) time if balanced, O(n^2) at worst."""
    def height(node):
        return 1 + max(height(node.left), height(node.right)) if node else 0

    if root is None:
        return True
    return (abs(height(root.left) - height(root.right)) <= 1
            and is_balanced_top_down(root.left)
            and is_balanced_top_down(root.right))


def is_balanced(root):
    """Return the height upward, or -1 once a subtree is unbalanced.
    O(n) time, O(h) space."""
    def height(node):
        if node is None:
            return 0
        left = height(node.left)
        if left == -1:
            return -1
        right = height(node.right)
        if right == -1 or abs(left - right) > 1:
            return -1
        return 1 + max(left, right)

    return height(root) != -1
