# 06. Linked List

> Nodes chained together with `next` pointers. Insertion and deletion take O(1) once you are at the right node, but there is no random indexing.

## Quick summary

Three skills cover almost every linked list problem.

1. **Dummy head + previous pointer** removes special cases when inserting or deleting at the head.
2. **In-place reversal** rewires links with `prev`, `cur`, and `nxt`.
3. **Fast and slow pointers** find the middle, detect cycles, or locate the n-th node from the end.

Always save `nxt = cur.next` before overwriting `cur.next`.

## Recognize it

- The input is `ListNode` (or a list of `ListNode` heads).
- "in place", "O(1) memory", "middle", "cycle", "n-th from the end", "reverse", "merge"

## Core concepts

```python
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next
```

- The local test runner (`lc test`) injects `ListNode` and converts arrays in `tests.json` into linked lists automatically.
- Walk a list with `cur = head` and `cur = cur.next` until `cur` is `None`.
- There is no `head[i]`, so reaching the n-th node takes n steps.
- Recursion on long lists can hit Python's recursion limit, so prefer an iterative loop when `n` can reach `10^5`.

## Templates

### 1. Reverse a list (#206)

```python
def reverse_list(head):
    prev = None
    while head:
        head.next, prev, head = prev, head, head.next
    return prev
```

### 2. Reverse part of a list (#92)

```python
def reverse_between(head, left, right):
    dummy = ListNode(0, head)
    prev = dummy
    for _ in range(left - 1):
        prev = prev.next            # node before the reversed part
    cur = prev.next
    for _ in range(right - left):
        nxt = cur.next              # move nxt to the front of the reversed part
        cur.next = nxt.next
        nxt.next = prev.next
        prev.next = nxt
    return dummy.next
```

### 3. Merge two sorted lists (#21)

```python
def merge_two_lists(l1, l2):
    dummy = tail = ListNode()
    while l1 and l2:
        if l1.val <= l2.val:
            tail.next, l1 = l1, l1.next
        else:
            tail.next, l2 = l2, l2.next
        tail = tail.next
    tail.next = l1 or l2
    return dummy.next
```

### 4. Middle, cycle, and cycle start (#876, #141, #142)

```python
def middle_node(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
    return slow                     # with two middles this returns the second one

def has_cycle(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            return True
    return False

def cycle_start(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:            # met inside the cycle
            slow = head
            while slow is not fast:
                slow = slow.next
                fast = fast.next
            return slow
    return None
```

### 5. Remove the n-th node from the end (#19)

```python
def remove_nth_from_end(head, n):
    dummy = ListNode(0, head)
    fast = dummy
    for _ in range(n):              # n steps ahead of slow
        fast = fast.next
    slow = dummy
    while fast.next:                # ends with slow just before the target
        slow = slow.next
        fast = fast.next
    slow.next = slow.next.next
    return dummy.next
```

### 6. Reorder list (#143)

```python
def reorder_list(head):
    if not head or not head.next:
        return head
    slow = fast = head
    while fast.next and fast.next.next:       # 1. slow stops on the first middle
        slow, fast = slow.next, fast.next.next
    second = slow.next
    slow.next = None
    prev = None
    while second:                            # 2. reverse the second half
        second.next, prev, second = prev, second, second.next
    first, second = head, prev
    while second:                            # 3. merge alternately
        a, b = first.next, second.next
        first.next, second.next = second, a
        first, second = a, b
    return head
```

### 7. Copy a list with a random pointer (#138)

```python
def copy_random_list(head):
    if not head:
        return None
    clone = {}                       # original node -> copy (LeetCode uses class _Node)
    cur = head
    while cur:
        clone[cur] = _Node(cur.val)
        cur = cur.next
    cur = head
    while cur:
        clone[cur].next = clone.get(cur.next)
        clone[cur].random = clone.get(cur.random)
        cur = cur.next
    return clone[head]
```

### 8. Add two numbers kept as lists (#2)

```python
def add_two_numbers(l1, l2):
    dummy = cur = ListNode()
    carry = 0
    while l1 or l2 or carry:
        a = l1.val if l1 else 0
        b = l2.val if l2 else 0
        carry, digit = divmod(a + b + carry, 10)
        cur.next = ListNode(digit)
        cur = cur.next
        l1 = l1.next if l1 else None
        l2 = l2.next if l2 else None
    return dummy.next
```

## Problem list

| # | Problem | Difficulty | Idea |
|---|---|---|---|
| 206 | Reverse Linked List | Easy | iterative reversal |
| 21 | Merge Two Sorted Lists | Easy | dummy + two pointers |
| 141 | Linked List Cycle | Easy | fast/slow |
| 876 | Middle of the Linked List | Easy | fast/slow |
| 142 | Linked List Cycle II | Medium | reset one pointer to the head |
| 143 | Reorder List | Medium | middle + reverse + merge |
| 19 | Remove Nth Node From End of List | Medium | gap of n |
| 138 | Copy List with Random Pointer | Medium | map original -> copy |
| 2 | Add Two Numbers | Medium | carry (solved) |
| 23 | Merge k Sorted Lists | Hard | heap (see Heaps) |
| 25 | Reverse Nodes in k-Group | Hard | reversal in chunks |
| 92 | Reverse Linked List II | Medium | head-insertion reversal |
| 24 | Swap Nodes in Pairs | Medium | dummy, re-link in pairs |
| 86 | Partition List | Medium | two dummy tails |
| 82 | Remove Duplicates from Sorted List II | Medium | dummy |
| 83 | Remove Duplicates from Sorted List | Easy | compare with the next node |
| 328 | Odd Even Linked List | Medium | two tails |
| 160 | Intersection of Two Linked Lists | Easy | two pointers switch lists |
| 203 | Remove Linked List Elements | Easy | dummy |
| 234 | Palindrome Linked List | Easy | middle + reverse + compare |
| 61 | Rotate List | Medium | close the ring, cut after the new last node |
| 445 | Add Two Numbers II | Medium | stacks or reversal |
| 148 | Sort List | Medium | merge sort on lists |
| 2095 | Delete the Middle Node of a Linked List | Medium | fast/slow |
| 2130 | Maximum Twin Sum of a Linked List | Medium | middle + reverse |
| 1669 | Merge In Between Linked Lists | Medium | skip to the cut points |
| 2807 | Insert Greatest Common Divisors in Linked List | Medium | gcd |

## Pitfalls

- Overwriting `.next` before saving it loses the rest of the list.
- Use a dummy head so inserting or deleting at the front needs no special-case code.
- `while fast and fast.next` lands on the second middle, while `while fast.next and fast.next.next` lands on the first middle (needed when splitting for reorder).
- Accessing `l1.next` crashes if `l1` is `None`, so guard with `if l1`.
- After merging two sorted lists, remember to attach the remaining tail with `tail.next = l1 or l2`.

## Related notes

- [Heaps](09-heaps.md) for Merge k Sorted Lists.
- [Design Problems](22-design-problems.md) for LRU Cache and Design Linked List.
