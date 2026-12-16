# 04. Sliding Window

> A subarray or substring is a contiguous block. Instead of re-checking every block in O(n^2), extend the right edge one step at a time and shrink the left edge only as far as needed to get O(n).

## Quick summary

- Keep a window `[l, r]` along with a small summary of what is inside it (a running sum, a `Counter`, or a set of distinct values).
- Advance `r` one element at a time, and shrink `l` whenever the window breaks the rule.
- Every element enters and leaves the window at most once, giving O(n) total time.

## Recognize it

- "longest / shortest / number of **subarrays** or **substrings**" with some property.
- **Contiguous** is the key clue. If elements can be skipped, it is not a sliding window (think DP, backtracking, or a hash map).
- The window property should be easy to update when one element enters or leaves, such as a sum, product, distinct count, or "at most k of something".
- Sliding window does not work for sums when negative numbers exist because the window sum is no longer monotonic. Use prefix sums with a hash map instead.
- A fixed-size window ("subarray of size k") is the simplest case.

## The three window shapes

- **Longest valid window** expands `r`, shrinks `l` while invalid, and then records `r - l + 1` once valid again.
- **Shortest valid window** expands `r` until valid, then shrinks `l` while still valid, recording `r - l + 1` right before each shrink step.
- **Count valid windows** adds `r - l + 1` at each valid `r`, since every start index from `l` to `r` forms a valid window ending at `r`.

## Templates

### 1. Longest substring without repeating characters (#3)

```python
def length_of_longest_substring(s):
    last = {}                    # char -> last index where it appeared
    l = best = 0
    for r, ch in enumerate(s):
        if ch in last and last[ch] >= l:
            l = last[ch] + 1     # jump past the previous occurrence
        last[ch] = r
        best = max(best, r - l + 1)
    return best
```

### 2. Generic longest window

```python
def longest_window(nums, k):
    """Length of the longest window whose sum is <= k (all values non-negative)."""
    l = best = total = 0
    for r in range(len(nums)):
        total += nums[r]                     # 1. element r enters the window
        while total > k:                     # 2. while invalid, shrink from the left
            total -= nums[l]
            l += 1
        best = max(best, r - l + 1)          # 3. window [l, r] is valid now
    return best
```

### 3. Shortest window (#209 Minimum Size Subarray Sum)

```python
def min_sub_array_len(target, nums):
    l = total = 0
    best = float("inf")
    for r, x in enumerate(nums):
        total += x
        while total >= target:               # while valid, shrink to find shorter ones
            best = min(best, r - l + 1)
            total -= nums[l]
            l += 1
    return best if best != float("inf") else 0
```

### 4. Minimum Window Substring (#76)

```python
from collections import Counter

def min_window(s, t):
    need = Counter(t)          # still needed per char (negative means extra copies)
    missing = len(t)           # total characters still needed
    l = 0
    best = (float("inf"), 0)   # (window length, start index)
    for r, ch in enumerate(s):
        if need[ch] > 0:
            missing -= 1
        need[ch] -= 1
        while missing == 0:                   # valid, shrink while it stays valid
            if r - l + 1 < best[0]:
                best = (r - l + 1, l)
            need[s[l]] += 1
            if need[s[l]] > 0:                # a required char just left the window
                missing += 1
            l += 1
    start, length = best[1], best[0]
    return "" if length == float("inf") else s[start:start + length]
```

### 5. Count subarrays with exactly K distinct (#992)

```python
from collections import Counter

def count_at_most(nums, k):
    """Number of subarrays with at most k distinct values."""
    cnt = Counter()
    l = total = 0
    for r, x in enumerate(nums):
        cnt[x] += 1
        while len(cnt) > k:
            cnt[nums[l]] -= 1
            if cnt[nums[l]] == 0:
                del cnt[nums[l]]
            l += 1
        total += r - l + 1          # every subarray ending at r with start >= l
    return total

def subarrays_with_k_distinct(nums, k):
    return count_at_most(nums, k) - count_at_most(nums, k - 1)
```

### 6. Fixed-size window (#643)

```python
def find_max_average(nums, k):
    total = sum(nums[:k])
    best = total
    for r in range(k, len(nums)):
        total += nums[r] - nums[r - k]      # one enters, one leaves
        best = max(best, total)
    return best / k
```

### 7. Sliding window maximum with monotonic deque (#239)

```python
from collections import deque

def max_sliding_window(nums, k):
    dq = deque()          # indexes whose values stay in decreasing order
    res = []
    for r, x in enumerate(nums):
        while dq and nums[dq[-1]] <= x:
            dq.pop()      # smaller older values can never be the max
        dq.append(r)
        if dq[0] <= r - k:
            dq.popleft()  # front is outside the window
        if r >= k - 1:
            res.append(nums[dq[0]])
    return res
```

## Problem list

| # | Problem | Difficulty | Idea |
|---|---|---|---|
| 3 | Longest Substring Without Repeating Characters | Medium | last-seen map |
| 209 | Minimum Size Subarray Sum | Medium | shortest window (non-negative values) |
| 424 | Longest Repeating Character Replacement | Medium | valid when `length - max_count <= k`, never shrink below best size |
| 438 | Find All Anagrams in a String | Medium | fixed-size Counter window |
| 567 | Permutation in String | Medium | fixed-size Counter window |
| 76 | Minimum Window Substring | Hard | need Counter + missing count |
| 713 | Subarray Product Less Than K | Medium | count windows |
| 904 | Fruit Into Baskets | Medium | at most 2 distinct |
| 992 | Subarrays with K Different Integers | Hard | `atMost(K) - atMost(K - 1)` |
| 930 | Binary Subarrays With Sum | Medium | atMost trick or prefix sums |
| 1438 | Longest Continuous Subarray With Absolute Diff <= Limit | Medium | monotonic deques for min and max |
| 2958 | Length of Longest Subarray With at Most K Frequency | Medium | Counter window |
| 2401 | Longest Nice Subarray | Medium | track the OR of the window |
| 643 | Maximum Average Subarray I | Easy | fixed-size |
| 219 | Contains Duplicate II | Easy | set as a window of the last k values |
| 1052 | Grumpy Bookstore Owner | Medium | fixed-size extra gain |
| 1208 | Get Equal Substrings Within Budget | Medium | longest window |
| 1423 | Maximum Points You Can Obtain from Cards | Medium | fixed-size window on the complement |
| 239 | Sliding Window Maximum | Hard | monotonic deque |

## Pitfalls

- Forgetting `l += 1` inside the shrink loop causes an infinite loop.
- Recomputing the window state from scratch each step, like `len(set(window))`, turns O(n) into O(n^2). Keep counts incrementally.
- For "exactly K" counts, do not try to count directly. Use `atMost(K) - atMost(K - 1)`.
- Negative numbers break monotonicity for window sums, so switch to prefix sums with a hash map.
- In shortest-window problems, record the length before shrinking, not after.
- For a fixed-size window, add the entering element and remove the leaving element in the same step.

## Related notes

- [Arrays & Hashing](01-arrays-and-hashing.md) for prefix sums when negative numbers appear.
- [Stack & Queue](05-stack-and-queue.md) for how a monotonic deque works.
- [Two Pointers](03-two-pointers.md) for the same pointer pattern without window state.
