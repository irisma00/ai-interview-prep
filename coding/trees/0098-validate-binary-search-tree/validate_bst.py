"""Validate Binary Search Tree:
https://leetcode.com/problems/validate-binary-search-tree/

n = number of nodes, h = height of the tree.
"""


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def is_valid_bst_brute(root):
    """Compare each node with its whole left and right subtrees.
    O(n^3) time on a chain, because each level copies lists."""
    def values(node):
        if node is None:
            return []
        return values(node.left) + [node.val] + values(node.right)

    if root is None:
        return True
    return (all(v < root.val for v in values(root.left))
            and all(v > root.val for v in values(root.right))
            and is_valid_bst_brute(root.left)
            and is_valid_bst_brute(root.right))


def is_valid_bst_inorder(root):
    """An inorder walk of a BST is strictly increasing.
    O(n) time, O(h) space."""
    stack, node, previous = [], root, None
    while stack or node:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        if previous is not None and node.val <= previous:
            return False
        previous = node.val
        node = node.right
    return True


def is_valid_bst(root, low=float("-inf"), high=float("inf")):
    """Pass down the open range that each node must fall in.
    O(n) time, O(h) space."""
    if root is None:
        return True
    if not low < root.val < high:
        return False
    return (is_valid_bst(root.left, low, root.val)
            and is_valid_bst(root.right, root.val, high))
