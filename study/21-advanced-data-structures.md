# 21. Advanced Structures (Fenwick Tree, Segment Tree, Sorted List, Random Picks)

> Rarely required, though when a problem mixes updates with range queries, a plain array is too slow.

## Quick summary

- Use **prefix sums** for a static array with many range queries (see [Arrays & Hashing](01-arrays-and-hashing.md)).
- When values change between queries, use a **Fenwick tree** for point updates and prefix sums, or a **segment tree** for any associative merge like sum, min, or max.
- Use `sortedcontainers.SortedList` when you need a dynamic sorted set or multiset (LeetCode runs Python 3.14 with `sortedcontainers 2.4.0` pre-installed, and locally you can install it with `py -m pip install sortedcontainers`).
- For O(1) insert, remove, and uniform random pick, pair an array with an index map and use swap-remove.

## Templates

### 1. Fenwick tree / Binary Indexed Tree (#307 Range Sum Query - Mutable)

```python
class Fenwick:
    """1-indexed point updates and prefix sums in O(log n)."""

    def __init__(self, n):
        self.n = n
        self.tree = [0] * (n + 1)

    def add(self, i, delta):
        """nums[i] += delta (i is 1-based)."""
        while i <= self.n:
            self.tree[i] += delta
            i += i & -i               # next node covering index i

    def prefix(self, i):
        """Sum of nums[1..i]."""
        total = 0
        while i > 0:
            total += self.tree[i]
            i -= i & -i
        return total

    def range_sum(self, l, r):
        return self.prefix(r) - self.prefix(l - 1)


class NumArray:
    def __init__(self, nums):
        self.nums = nums
        self.fenwick = Fenwick(len(nums))
        for i, v in enumerate(nums, start=1):
            self.fenwick.add(i, v)

    def update(self, index, val):
        self.fenwick.add(index + 1, val - self.nums[index])
        self.nums[index] = val

    def sumRange(self, left, right):
        return self.fenwick.range_sum(left + 1, right + 1)
```

### 2. Iterative segment tree

```python
class SegmentTree:
    """Range queries over any associative merge function with point updates."""

    def __init__(self, nums, merge, identity):
        self.merge = merge
        self.identity = identity          # neutral element for merge
        self.n = len(nums)
        self.size = 1
        while self.size < max(self.n, 1):
            self.size <<= 1
        self.t = [identity] * (2 * self.size)
        for i, v in enumerate(nums):
            self.t[self.size + i] = v
        for i in range(self.size - 1, 0, -1):
            self.t[i] = merge(self.t[2 * i], self.t[2 * i + 1])

    def update(self, i, value):
        i += self.size
        self.t[i] = value
        i >>= 1
        while i:
            self.t[i] = self.merge(self.t[2 * i], self.t[2 * i + 1])
            i >>= 1

    def query(self, l, r):
        """Combined value of nums[l..r] inclusive."""
        res = self.identity
        l += self.size
        r += self.size + 1
        while l < r:
            if l & 1:
                res = self.merge(res, self.t[l])
                l += 1
            if r & 1:
                r -= 1
                res = self.merge(res, self.t[r])
            l >>= 1
            r >>= 1
        return res
```

Example usage

```python
st = SegmentTree([2, 1, 5, 3, 4], merge=lambda a, b: a + b, identity=0)
st.query(1, 3)      # 9
st.update(2, 10)    # array is now [2, 1, 10, 3, 4]
st.query(0, 4)      # 20
```

### 3. Sorted dynamic set (#729 My Calendar I / #480 Sliding Window Median)

```python
from sortedcontainers import SortedList

sl = SortedList([5, 1, 9])
sl.add(4)                   # [1, 4, 5, 9]
sl.remove(1)                # [4, 5, 9]
sl.bisect_left(4)           # 0, index of first element >= 4
sl[0]                       # 4, smallest element
len(sl)                     # 3
```

### 4. Random pick with O(1) insert and remove (#380)

```python
import random

class RandomizedSet:
    def __init__(self):
        self.nums = []
        self.pos = {}                    # value -> index in nums

    def insert(self, val):
        if val in self.pos:
            return False
        self.pos[val] = len(self.nums)
        self.nums.append(val)
        return True

    def remove(self, val):
        if val not in self.pos:
            return False
        i, last = self.pos[val], self.nums[-1]
        self.nums[i] = last              # move last element into the removed slot
        self.pos[last] = i
        self.nums.pop()
        del self.pos[val]
        return True

    def getRandom(self):
        return random.choice(self.nums)
```

### 5. Reservoir sampling (#382 Linked List Random Node)

```python
import random

class Solution:
    def __init__(self, head):
        self.head = head

    def getRandom(self):
        result, node, n = self.head, self.head.next, 1
        while node:
            n += 1
            if random.randint(1, n) == n:      # pick n-th node with probability 1/n
                result = node
            node = node.next
        return result.val
```

## Problem list

| # | Problem | Difficulty | Idea |
|---|---|---|---|
| 303 | Range Sum Query - Immutable | Easy | prefix sums |
| 304 | Range Sum Query 2D - Immutable | Medium | 2D prefix sums |
| 307 | Range Sum Query - Mutable | Medium | Fenwick tree |
| 327 | Count of Range Sum | Hard | prefix sums + merge sort or Fenwick |
| 315 | Count of Smaller Numbers After Self | Hard | merge sort or Fenwick |
| 380 | Insert Delete GetRandom O(1) | Medium | array + index map |
| 382 | Linked List Random Node | Medium | reservoir sampling |
| 493 | Reverse Pairs | Hard | merge sort or Fenwick |
| 528 | Random Pick with Weight | Medium | prefix sums + binary search |
| 981 | Time Based Key-Value Store | Medium | bisect on timestamps |
| 1146 | Snapshot Array | Medium | bisect over the history of each cell |
| 632 | Smallest Range Covering Elements from K Lists | Hard | heap / merged sweep |
| 732 | My Calendar III | Hard | sweep line / segment tree |
| 850 | Rectangle Area II | Hard | sweep line + segment tree |
| 218 | The Skyline Problem | Hard | sweep line + heap |
| 381 | Insert Delete GetRandom O(1) - Duplicates allowed | Hard | array + sets of indexes |
| 398 | Random Pick Index | Medium | reservoir sampling |
| 1851 | Minimum Interval to Include Each Query | Hard | sort + heap |

## Pitfalls

- Fenwick trees are 1-indexed, so convert `index + 1` once at the boundary instead of scattering `+ 1` everywhere.
- Segment tree padding relies on the identity value. Use `float("inf")` for `min` and `float("-inf")` for `max` so unused leaves never affect queries.
- Lazy propagation is only needed for **range updates**. Point updates work directly on the iterative tree above.
- Swap-remove must update `self.pos[last] = i` before deleting `val`, which cleanly handles the case where `val` was already the last element.
- In reservoir sampling, at step `n` the new item must replace the current choice with probability `1 / n`.

## Related notes

- [Arrays & Hashing](01-arrays-and-hashing.md) for prefix sums and difference arrays.
- [Intervals](16-intervals.md) for sorted lists and sweeps.
- [Design Problems](22-design-problems.md) for class-design patterns.
