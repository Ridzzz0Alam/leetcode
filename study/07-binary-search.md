# 07. Binary Search

> Halve the search space at every step for O(log n) time. It works on any **monotonic** yes/no question, not only on sorted arrays.

## Quick summary

- On a sorted array, use it to find a target or the first or last spot where a condition flips.
- On an implied range ("minimum speed, capacity, or maximum value that still works"), binary search **on the answer**.
- Stick to one loop template (`while lo < hi`) where both `lo` and `hi` stay valid candidates and the loop finishes at `lo == hi`.

## Recognize it

- Sorted (or rotated sorted) array, or "first/last occurrence"
- "minimize the maximum", "largest value such that", "smallest x such that...", "minimum time / capacity / speed needed"
- The feasibility check is monotonic, meaning once it turns true it stays true (or once false it stays false).
- Constraints are huge (such as `10^9` or more), making a linear scan of answers impossible.

## Core concepts

### The two loop styles

| Style | Meaning | Loop | Answer |
|---|---|---|---|
| Shrink (preferred) | answer is in `[lo, hi]`, both inclusive | `while lo < hi`, move `hi = mid` or `lo = mid + 1` | `lo` when the loop ends |
| Classic | search for a target in `[lo, hi]` | `while lo <= hi`, move `hi = mid - 1` or `lo = mid + 1` | return `mid` inside the loop |

In the shrink style, when `mid` could be the answer you must set `hi = mid` (never `mid - 1`), or you risk skipping the true answer.

### `bisect_left` and `bisect_right`

For a sorted list `a` and a value `x`, you have two helpers.

- `bisect_left(a, x)` returns the first index `i` where `a[i] >= x` (before any existing `x`).
- `bisect_right(a, x)` returns the first index `i` where `a[i] > x` (after any existing `x`).

```python
from bisect import bisect_left, bisect_right

a = [1, 3, 3, 5, 7]
l, r = bisect_left(a, 3), bisect_right(a, 3)
(l, r)                     # (1, 3), meaning the 3s occupy indexes 1 and 2
r - l                      # 2, how many times 3 occurs
bisect_left(a, 4)          # 3, insertion point since 4 is missing
bisect_left(a, 9)          # 5 == len(a), past the end
```

### Binary search on the answer

When a problem asks for "the smallest value of `x` such that `check(x)` is true", follow three steps.

1. Pick a range `[lo, hi]` that definitely contains the answer (often `1 .. max(nums)`).
2. Make sure `check` is monotonic, so if `x` works then every larger `x` also works.
3. Binary search for the first `True`.

## Templates

### 1. First position where a condition becomes true

```python
def binary_search(lo, hi, check):
    """Smallest x in [lo, hi] with check(x) True (False...False, True...True)."""
    while lo < hi:
        mid = (lo + hi) // 2
        if check(mid):
            hi = mid          # mid works, answer is mid or to its left
        else:
            lo = mid + 1      # mid fails, answer is strictly to its right
    return lo
```

### 2. Classic search (#704)

```python
def search(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1
```

### 3. First and last position (#34)

```python
from bisect import bisect_left, bisect_right

def search_range(nums, target):
    l = bisect_left(nums, target)
    if l == len(nums) or nums[l] != target:
        return [-1, -1]
    return [l, bisect_right(nums, target) - 1]
```

### 4. Search insert position (#35)

```python
from bisect import bisect_left

def search_insert(nums, target):
    return bisect_left(nums, target)
```

### 5. Rotated sorted array (#33)

```python
def search_rotated(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[lo] <= nums[mid]:                 # left half is sorted
            if nums[lo] <= target < nums[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        else:                                     # right half is sorted
            if nums[mid] < target <= nums[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1
```

### 6. Find minimum in a rotated sorted array (#153)

```python
def find_min(nums):
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] > nums[hi]:      # minimum is in the right half
            lo = mid + 1
        else:                         # mid could still be the minimum
            hi = mid
    return nums[lo]
```

### 7. Find a peak element (#162)

```python
def find_peak_element(nums):
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] < nums[mid + 1]:    # a peak exists on the rising side
            lo = mid + 1
        else:
            hi = mid
    return lo
```

### 8. Search on the answer (#875 Koko Eating Bananas)

```python
def min_eating_speed(piles, h):
    def feasible(k):
        return sum((p + k - 1) // k for p in piles) <= h   # ceil(p / k) hours per pile

    lo, hi = 1, max(piles)
    while lo < hi:
        mid = (lo + hi) // 2
        if feasible(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo
```

### 9. Search in a row- and column-sorted matrix (#240)

```python
def search_matrix_ii(matrix, target):
    r, c = 0, len(matrix[0]) - 1        # start at the top-right corner
    while r < len(matrix) and c >= 0:
        if matrix[r][c] == target:
            return True
        if matrix[r][c] > target:
            c -= 1                      # everything below in this column is bigger
        else:
            r += 1                      # everything left in this row is smaller
    return False
```

### 10. Search in a fully sorted matrix (#74)

```python
def search_matrix(matrix, target):
    if not matrix or not matrix[0]:
        return False
    C = len(matrix[0])
    lo, hi = 0, len(matrix) * C - 1          # treat matrix as one flat sorted array
    while lo <= hi:
        mid = (lo + hi) // 2
        v = matrix[mid // C][mid % C]
        if v == target:
            return True
        if v < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return False
```

## Problem list

| # | Problem | Difficulty | Idea |
|---|---|---|---|
| 704 | Binary Search | Easy | classic |
| 35 | Search Insert Position | Easy | bisect_left |
| 34 | Find First and Last Position of Element in Sorted Array | Medium | bisect_left / bisect_right |
| 33 | Search in Rotated Sorted Array | Medium | which half is sorted |
| 81 | Search in Rotated Sorted Array II | Medium | skip equal ends, worst case O(n) |
| 153 | Find Minimum in Rotated Sorted Array | Medium | compare mid with hi |
| 154 | Find Minimum in Rotated Sorted Array II | Hard | same with duplicates |
| 69 | Sqrt(x) | Easy | search on the answer |
| 367 | Valid Perfect Square | Easy | search on the answer |
| 374 | Guess Number Higher or Lower | Easy | classic |
| 278 | First Bad Version | Easy | first True |
| 162 | Find Peak Element | Medium | follow the rising side |
| 852 | Peak Index in a Mountain Array | Medium | same |
| 540 | Single Element in a Sorted Array | Medium | pair up by index parity |
| 744 | Find Smallest Letter Greater Than Target | Easy | bisect_right |
| 74 | Search a 2D Matrix | Medium | treat as a flat array |
| 240 | Search a 2D Matrix II | Medium | start at a corner |
| 378 | Kth Smallest Element in a Sorted Matrix | Medium | search on the answer |
| 4 | Median of Two Sorted Arrays | Hard | binary search on the partition |
| 875 | Koko Eating Bananas | Medium | search on the answer |
| 1011 | Capacity To Ship Packages Within D Days | Medium | search on the answer |
| 410 | Split Array Largest Sum | Hard | search on the answer |
| 1482 | Minimum Number of Days to Make m Bouquets | Medium | search on the answer |
| 1283 | Find the Smallest Divisor Given a Threshold | Medium | search on the answer |
| 1760 | Minimum Limit of Balls in a Bag | Medium | search on the answer |
| 2064 | Minimized Maximum of Products Distributed to Any Store | Medium | search on the answer |
| 2187 | Minimum Time to Complete Trips | Medium | search on the answer |
| 2616 | Minimize the Maximum Difference of Pairs | Medium | greedy check |
| 1201 | Ugly Number III | Medium | count multiples, search on the answer |
| 300 | Longest Increasing Subsequence | Medium | DP with bisect (see DP) |
| 981 | Time Based Key-Value Store | Medium | bisect on timestamps |
| 1146 | Snapshot Array | Medium | bisect over (snap_id, value) records |

## Pitfalls

- Do not mix the two loop styles. `hi = mid - 1` in the shrink style can skip the answer, and `hi = mid` in the classic style can loop forever.
- `(lo + hi) // 2` rounds down. If you ever search for the **last** true value with `lo = mid`, round up using `(lo + hi + 1) // 2` so `lo` cannot get stuck.
- When searching on the answer, `hi` must be feasible. If `check(lo)` is still false after the loop, no valid answer exists in `[lo, hi]`.
- The last occurrence of `x` is `bisect_right(a, x) - 1`, not `bisect_right(a, x)`.
- On "search on the answer" problems, each check usually costs O(n), so the total runtime is O(n log(range)).
- A rotated array with duplicates can break the sorted-half test, so shrink equal ends first when `nums[lo] == nums[mid] == nums[hi]`.

## Related notes

- [Heaps](09-heaps.md) for top-K with a heap vs quickselect or binary search.
- [DP I](13-dp-1d.md) for Longest Increasing Subsequence in O(n log n).
- [Matrices](02-matrices.md) for grid problems solved with search.
