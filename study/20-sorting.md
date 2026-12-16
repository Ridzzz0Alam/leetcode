# 20. Sorting

> Sorting is often the preprocessing step that turns a tricky search or matching problem into a simple linear scan.

## Quick summary

- `sorted(a)` returns a new sorted list, while `a.sort()` sorts in place and returns `None`. Both are stable (Timsort) and take O(n log n) time.
- Pass `key=` to sort by a derived value, or `functools.cmp_to_key` when two items must be compared pairwise.
- Ask which sort order makes the rest of the problem obvious, such as by end time for intervals, by length for matching, or by saving for scheduling.
- Small integer ranges allow O(n) sorting with counting sort or bucket sort.
- Find the k-th element in O(n) average time without a full sort using quickselect.
- Use merge sort when you need to count inversions or pairs while merging.

## Templates

### 1. Sort keys

```python
from functools import cmp_to_key

people = [("Ann", 30), ("Bob", 25), ("Cid", 30)]
sorted(people, key=lambda p: p[1])                # by age (Ann stays before Cid)
sorted(people, key=lambda p: (p[1], p[0]))        # by age, then name
sorted(people, key=lambda p: p[1], reverse=True)  # by age, descending

def by_value_desc(x, y):
    return y - x          # negative means x first, positive means y first, 0 means equal

sorted([3, 1, 2], key=cmp_to_key(by_value_desc))   # [3, 2, 1]
```

### 2. Largest number with a custom comparator (#179)

```python
from functools import cmp_to_key

def largest_number(nums):
    nums = [str(x) for x in nums]

    def compare(a, b):
        if a + b > b + a:          # a should come before b
            return -1
        if a + b < b + a:
            return 1
        return 0

    nums.sort(key=cmp_to_key(compare))
    return "".join(nums) if nums[0] != "0" else "0"
```

### 3. Merge sort (#912 Sort an Array)

```python
def merge_sort(nums):
    if len(nums) <= 1:
        return nums
    mid = len(nums) // 2
    left, right = merge_sort(nums[:mid]), merge_sort(nums[mid:])
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    out.extend(left[i:])
    out.extend(right[j:])
    return out
```

### 4. Count while merging (#315 Count of Smaller Numbers After Self)

```python
def count_smaller(nums):
    n = len(nums)
    idx = list(range(n))                  # sort indexes rather than values
    count = [0] * n
    buf = [0] * n

    def sort(lo, hi):
        if hi - lo <= 1:
            return
        mid = (lo + hi) // 2
        sort(lo, mid)
        sort(mid, hi)
        i, j, k = lo, mid, lo
        while i < mid or j < hi:
            if j == hi or (i < mid and nums[idx[i]] <= nums[idx[j]]):
                count[idx[i]] += j - mid   # right items already placed are smaller
                buf[k] = idx[i]
                i += 1
            else:
                buf[k] = idx[j]
                j += 1
            k += 1
        idx[lo:hi] = buf[lo:hi]

    sort(0, n)
    return count
```

### 5. Quickselect (#215 Kth Largest Element)

```python
import random

def quickselect(nums, k):
    """k-th smallest (0-indexed) in O(n) average time."""
    lo, hi = 0, len(nums) - 1
    while True:
        if lo == hi:
            return nums[lo]
        p = random.randint(lo, hi)
        nums[p], nums[hi] = nums[hi], nums[p]      # park pivot at the end
        pivot = nums[hi]
        i = lo                                    # next slot below pivot
        for j in range(lo, hi):
            if nums[j] < pivot:
                nums[i], nums[j] = nums[j], nums[i]
                i += 1
        nums[i], nums[hi] = nums[hi], nums[i]      # move pivot to final index i
        if i == k:
            return pivot
        if i < k:
            lo = i + 1
        else:
            hi = i - 1
```

### 6. Counting sort for small non-negative integers

```python
def counting_sort(nums, max_value):
    count = [0] * (max_value + 1)
    for x in nums:
        count[x] += 1
    out = []
    for value, c in enumerate(count):
        out.extend([value] * c)
    return out
```

## Problem list

| # | Problem | Difficulty | Idea |
|---|---|---|---|
| 1051 | Height Checker | Easy | counting sort |
| 912 | Sort an Array | Medium | merge sort / heap sort |
| 215 | Kth Largest Element in an Array | Medium | quickselect or heap |
| 179 | Largest Number | Medium | custom comparator |
| 274 | H-Index | Medium | sort |
| 275 | H-Index II | Medium | sorted input, binary search |
| 406 | Queue Reconstruction by Height | Medium | sort by height, insert by position |
| 451 | Sort Characters By Frequency | Medium | Counter + sort |
| 56 | Merge Intervals | Medium | sort by start (see Intervals) |
| 75 | Sort Colors | Medium | three-way partition (see Two Pointers) |
| 148 | Sort List | Medium | merge sort on a linked list |
| 300 | Longest Increasing Subsequence | Medium | sort + LIS (#354 Russian Doll Envelopes) |
| 973 | K Closest Points to Origin | Medium | sort or heap |
| 324 | Wiggle Sort II | Medium | partition, then interleave |
| 315 | Count of Smaller Numbers After Self | Hard | merge sort counting |
| 493 | Reverse Pairs | Hard | merge sort counting |
| 327 | Count of Range Sum | Hard | merge sort on prefix sums |
| 354 | Russian Doll Envelopes | Hard | sort one key, LIS on the other |

## Pitfalls

- `list.sort()` returns `None`, so writing `nums = nums.sort()` turns `nums` into `None`.
- A `cmp_to_key` comparator must return a negative, zero, or positive integer, never a boolean.
- Sorting mutates the list in place, so copy with `nums[:]` when you still need the original order.
- Python's sort is stable, though adding an explicit second tie-breaker key makes your intent clear.
- For nested pairs like Russian Doll Envelopes, sort the first key ascending and the second key **descending** so items with equal first keys cannot chain into a longer subsequence.

## Related notes

- [Heaps](09-heaps.md) for top-K using a heap.
- [Intervals](16-intervals.md) for sorting intervals by start or end.
- [DP I](13-dp-1d.md) for LIS after sorting.
