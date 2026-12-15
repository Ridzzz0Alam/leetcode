from __future__ import annotations

from collections import deque
from typing import Any


class ListNode:
    def __init__(self, val: int = 0, next: ListNode | None = None):
        self.val = val
        self.next = next

    def __repr__(self) -> str:
        return f"ListNode({linked_list_to_list(self)})"


class TreeNode:
    def __init__(
        self,
        val: int = 0,
        left: TreeNode | None = None,
        right: TreeNode | None = None,
    ):
        self.val = val
        self.left = left
        self.right = right

    def __repr__(self) -> str:
        return f"TreeNode({tree_to_list(self)})"


def list_to_linked_list(values: list[Any] | None) -> ListNode | None:
    if not values:
        return None
    dummy = ListNode(0)
    curr = dummy
    for v in values:
        curr.next = ListNode(v)
        curr = curr.next
    return dummy.next


def linked_list_to_list(head: ListNode | None, max_nodes: int = 100_000) -> list[Any]:
    out: list[Any] = []
    curr = head
    steps = 0
    while curr is not None and steps < max_nodes:
        out.append(curr.val)
        curr = curr.next
        steps += 1
    return out


def list_to_tree(values: list[Any] | None) -> TreeNode | None:
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    queue: deque[TreeNode] = deque([root])
    i = 1
    n = len(values)
    while queue and i < n:
        node = queue.popleft()
        if i < n and values[i] is not None:
            node.left = TreeNode(values[i])
            queue.append(node.left)
        i += 1
        if i < n and values[i] is not None:
            node.right = TreeNode(values[i])
            queue.append(node.right)
        i += 1
    return root


def tree_to_list(root: TreeNode | None) -> list[Any]:
    if root is None:
        return []
    out: list[Any] = []
    queue: deque[TreeNode | None] = deque([root])
    while queue:
        node = queue.popleft()
        if node is None:
            out.append(None)
        else:
            out.append(node.val)
            queue.append(node.left)
            queue.append(node.right)
    while out and out[-1] is None:
        out.pop()
    return out


def deserialize_value(value: Any, lc_type: str | None) -> Any:
    """Convert JSON-parsed value into a LeetCode runtime type when needed."""
    if not lc_type:
        return value
    t = lc_type.strip()
    if t == "ListNode":
        return list_to_linked_list(value)
    if t == "ListNode[]":
        return [list_to_linked_list(item) for item in value]
    if t == "TreeNode":
        return list_to_tree(value)
    if t == "TreeNode[]":
        return [list_to_tree(item) for item in value]
    return value


def serialize_value(value: Any) -> Any:
    """Convert LeetCode runtime types back to plain JSON-comparable values."""
    if isinstance(value, ListNode):
        return linked_list_to_list(value)
    if isinstance(value, TreeNode):
        return tree_to_list(value)
    if isinstance(value, list):
        return [serialize_value(v) for v in value]
    if isinstance(value, tuple):
        return [serialize_value(v) for v in value]
    return value
