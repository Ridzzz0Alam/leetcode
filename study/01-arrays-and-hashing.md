# 01. Arrays & Hashing

> These are your default tools. Whenever a problem asks "have I seen this before?", "how many times?", or "find a matching pair", a hash map or hash set is usually the right place to start.

## Quick summary

- An **array** gives O(1) reads and writes by index, and O(n) inserts or deletes in the middle. Most array problems come down to scanning in the right order while carrying a bit of extra state.
- A **hash map** (`dict`) maps `key -> value` in O(1) average time. A **hash set** (`set`) checks membership in O(1) average time.
- The classic trade is **memory for time**. Save what you have already seen (a value, a prefix sum, or a count) so you never need a second loop.

## Recognize it

- "return the **indices** of the two numbers that add up to..."
- "contains **duplicate**", "seen before", "first unique", "count of each..."
- "group by shared property"
- "longest run of consecutive values"
- "subarray sum equals k"
- Constraints like `1 <= nums[i] <= n` (values are a permutation of 1..n), which hint at index-as-hash tricks.

## Core concepts

### Array basics in Python

```python
a = [3, 1, 4, 1, 5]
a[0], a[-1]                   # first and last element
a[1:3]                        # slice [1, 4] (end exclusive), returns a copy
len(a)                        # length
a.append(9)                   # O(1) amortized
a.pop()                       # remove and return last, O(1)
a.insert(0, 7)                # O(n), shifts everything right
a.remove(4)                   # O(n), removes the first 4 (ValueError if missing)
del a[1]                      # O(n), delete by index
a.sort()                      # in place, returns None
sorted(a)                     # returns a new sorted list
a[::-1]                       # reversed copy
list(zip([1, 2], [3, 4]))     # [(1, 3), (2, 4)]
list(enumerate(a))            # [(0, a[0]), (1, a[1]), ...]
```

### Hash map basics

```python
from collections import Counter, defaultdict

d = {}
d["x"] = 1
d.get("y", 0)                   # 0 if "y" is missing (never crashes)
d["k"] = d.get("k", 0) + 1      # count
s = set()
s.add(3)
s.discard(3)                    # discard does not raise if absent
Counter("aabbc")                # Counter({'a': 2, 'b': 2, 'c': 1})
g = defaultdict(list)           # g[anything] starts as []
g["anagram"].append("x")
```

- **Keys must be hashable.** Numbers, strings, tuples, and `frozenset` work. A `list` is not hashable, so convert it with `tuple(lst)`.
- A `Counter` is a `dict` subclass, so `.most_common(k)`, `+`, `-`, `&`, and `|` all work.
- Python dicts preserve insertion order, which helps on "first occurrence" problems.
- Worst-case hash lookups are O(n), though interview problems treat them as O(1) on average.

## Templates

### 1. Two Sum (#1)

```python
def two_sum(nums, target):
    seen = {}                       # value -> index
    for i, x in enumerate(nums):
        if target - x in seen:
            return [seen[target - x], i]
        seen[x] = i
```

### 2. Group by a canonical key (#49 Group Anagrams)

```python
from collections import defaultdict

def group_anagrams(strs):
    groups = defaultdict(list)
    for w in strs:
        key = "".join(sorted(w))     # "eat" and "tea" -> "aet"
        groups[key].append(w)
    return list(groups.values())
```

### 3. Top K frequent with buckets (#347)

```python
from collections import Counter

def top_k_frequent(nums, k):
    count = Counter(nums)
    buckets = [[] for _ in range(len(nums) + 1)]   # buckets[c] = values seen c times
    for x, c in count.items():
        buckets[c].append(x)
    out = []
    for c in range(len(buckets) - 1, 0, -1):       # highest count first
        out.extend(buckets[c])
        if len(out) >= k:
            return out[:k]
```

### 4. Longest consecutive sequence (#128)

```python
def longest_consecutive(nums):
    s = set(nums)
    best = 0
    for x in s:
        if x - 1 in s:
            continue                # x is not the start of a run, skip it
        y = x
        while y + 1 in s:
            y += 1
        best = max(best, y - x + 1)
    return best
```

### 5. Prefix sums

```python
def prefix_sums(nums):
    pre = [0]
    for x in nums:
        pre.append(pre[-1] + x)
    return pre
# sum of nums[l..r] (inclusive) == pre[r + 1] - pre[l]
```

### 6. Subarray sum equals K (#560)

```python
from collections import defaultdict

def subarray_sum(nums, k):
    seen = defaultdict(int)
    seen[0] = 1                       # empty prefix has sum 0 once
    total = ans = 0
    for x in nums:
        total += x
        ans += seen[total - k]        # earlier prefixes ending k below total
        seen[total] += 1
    return ans
```

### 7. Kadane's algorithm (#53 Maximum Subarray)

```python
def max_sub_array(nums):
    best = cur = nums[0]
    for x in nums[1:]:
        cur = max(x, cur + x)         # extend the run, or start fresh at x
        best = max(best, cur)
    return best
```

### 8. Boyer-Moore majority vote (#169)

```python
def majority_element(nums):
    cand, votes = None, 0
    for x in nums:
        if votes == 0:
            cand = x
        votes += 1 if x == cand else -1
    return cand
```

### 9. Difference array (range updates, one final read)

```python
def apply_updates(n, updates):
    """updates = [(l, r, v), ...], add v to every cell in [l, r] and return the final array."""
    diff = [0] * (n + 1)
    for l, r, v in updates:
        diff[l] += v
        diff[r + 1] -= v            # cancel the effect after r
    out, running = [], 0
    for i in range(n):
        running += diff[i]          # running sum of diff gives value at cell i
        out.append(running)
    return out
```

### 10. Values as indexes (#448 Find Disappeared Numbers)

```python
def find_disappeared_numbers(nums):
    """1 <= nums[i] <= n, mark index |v|-1 negative so positive indexes show what is missing."""
    for v in nums:
        i = abs(v) - 1
        nums[i] = -abs(nums[i])
    return [i + 1 for i, v in enumerate(nums) if v > 0]
```

## Problem list

| # | Problem | Difficulty | Idea |
|---|---|---|---|
| 1 | Two Sum | Easy | map value -> index |
| 217 | Contains Duplicate | Easy | set |
| 242 | Valid Anagram | Easy | Counter or sorted key |
| 49 | Group Anagrams | Medium | canonical key |
| 347 | Top K Frequent Elements | Medium | Counter + buckets (or heap) |
| 238 | Product of Array Except Self | Medium | prefix/suffix products, no division |
| 128 | Longest Consecutive Sequence | Medium | set, only count from run starts |
| 560 | Subarray Sum Equals K | Medium | prefix sums + hash map |
| 525 | Contiguous Array | Medium | prefix sum of (+1/-1), first index of each sum |
| 974 | Subarray Sums Divisible by K | Medium | prefix sum mod K counts |
| 53 | Maximum Subarray | Medium | Kadane |
| 152 | Maximum Product Subarray | Medium | track max and min ending here |
| 169 | Majority Element | Easy | Boyer-Moore |
| 121 | Best Time to Buy and Sell Stock | Easy | keep min price so far |
| 287 | Find the Duplicate Number | Medium | cycle detection (see Linked List) |
| 41 | First Missing Positive | Hard | place each value at its index in place |
| 448 | Find All Numbers Disappeared in an Array | Easy | mark by sign |
| 442 | Find All Duplicates in an Array | Medium | mark by sign |
| 268 | Missing Number | Easy | sum or XOR |
| 36 | Valid Sudoku | Medium | 27 sets for rows, columns, and boxes |
| 290 | Word Pattern | Easy | two dicts, both directions |
| 205 | Isomorphic Strings | Easy | same idea |
| 1109 | Corporate Flight Bookings | Medium | difference array |

## Pitfalls

- Mutating a list while iterating over it (inserting or deleting) skips elements. Build a new list or iterate over indexes instead.
- `a.sort()` returns `None`, while `sorted(a)` returns a new list.
- Watch prefix-sum index offsets. With `pre[0] = 0`, the sum of `nums[l..r]` is `pre[r + 1] - pre[l]`.
- Negative numbers break sliding window for sums, so use prefix sums with a hash map instead.
- Do not forget `seen[0] = 1` in the subarray-sum trick.
- Python's `%` keeps the sign of the divisor, so `-7 % 3 == 2` in Python while other languages give `-1`.
- Using a `list` as a dict key raises `TypeError`, so convert it to a `tuple`.

## Related notes

- [Two Pointers](03-two-pointers.md) and [Sliding Window](04-sliding-window.md) when the subarray must be contiguous.
- [Sorting](20-sorting.md) for custom ordering before grouping.
- [Heaps](09-heaps.md) for top-K when bucketing by frequency does not fit.
