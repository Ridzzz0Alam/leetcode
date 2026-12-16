# 16. Intervals

> Problems about ranges `[start, end]` where you merge overlaps, count how many cover a point, find gaps, or schedule meetings.

## Quick summary

- Sort the intervals first (usually by start time, or by end time when maximizing how many you can keep).
- When `a <= c`, `[a, b]` and `[c, d]` overlap if and only if `c <= b`, and merging them gives `[a, max(b, d)]`.
- A **sweep line** turns each interval into two events (`+1` at start, `-1` at end) and walks the sorted timeline to track active overlaps.
- If a sorted list grows dynamically, keep it ordered with `bisect` and `insort`.

## Recognize it

- The input is a list of `[start, end]` pairs.
- "merge", "overlap", "meeting rooms", "insert", "non-overlapping", "minimum number of rooms", "free time"

## Templates

### 1. Merge overlapping intervals (#56)

```python
def merge(intervals):
    intervals.sort()
    res = []
    for s, e in intervals:
        if res and s <= res[-1][1]:        # overlaps the last merged interval
            res[-1][1] = max(res[-1][1], e)
        else:
            res.append([s, e])
    return res
```

### 2. Insert an interval into a sorted, disjoint list (#57)

```python
def insert(intervals, new_interval):
    s, e = new_interval
    res = []
    i = 0
    n = len(intervals)
    while i < n and intervals[i][1] < s:      # entirely before, keep as is
        res.append(intervals[i])
        i += 1
    while i < n and intervals[i][0] <= e:      # overlapping, absorb into [s, e]
        s = min(s, intervals[i][0])
        e = max(e, intervals[i][1])
        i += 1
    res.append([s, e])
    res.extend(intervals[i:])                  # entirely after, keep as is
    return res
```

### 3. Can one person attend all meetings? (#252 Meeting Rooms)

```python
def can_attend_meetings(intervals):
    intervals.sort()
    return all(b[0] >= a[1] for a, b in zip(intervals, intervals[1:]))
```

### 4. Minimum number of meeting rooms (#253 Meeting Rooms II)

```python
import heapq

def min_meeting_rooms(intervals):
    intervals.sort()                     # sort by start time
    rooms = []                           # min-heap of ongoing end times
    for s, e in intervals:
        if rooms and rooms[0] <= s:      # a room freed up before s
            heapq.heappop(rooms)
        heapq.heappush(rooms, e)
    return len(rooms)
```

### 5. Sweep line for maximum overlap

```python
def max_overlap(intervals):
    """Intervals are [start, end), touching at one point does not count as overlap."""
    events = []
    for s, e in intervals:
        events.append((s, 1))
        events.append((e, -1))
    events.sort()                          # at equal times -1 sorts before +1
    current = best = 0
    for _, delta in events:
        current += delta
        best = max(best, current)
    return best
```

### 6. Intersections of two sorted interval lists (#986)

```python
def interval_intersection(a, b):
    i = j = 0
    res = []
    while i < len(a) and j < len(b):
        lo = max(a[i][0], b[j][0])
        hi = min(a[i][1], b[j][1])
        if lo <= hi:
            res.append([lo, hi])
        if a[i][1] < b[j][1]:              # interval ending first cannot overlap further
            i += 1
        else:
            j += 1
    return res
```

### 7. Keep a sorted list under insertions (#729 My Calendar I)

```python
from bisect import bisect_left, insort

class MyCalendar:
    def __init__(self):
        self.booked = []                   # sorted, non-overlapping [start, end)

    def book(self, start, end):
        i = bisect_left(self.booked, [end, 0])      # first booking starting at or after end
        if i > 0 and self.booked[i - 1][1] > start: # previous booking ends after start
            return False
        insort(self.booked, [start, end])
        return True
```

## Problem list

| # | Problem | Difficulty | Idea |
|---|---|---|---|
| 56 | Merge Intervals | Medium | sort by start, merge |
| 57 | Insert Interval | Medium | before / absorb / after |
| 252 | Meeting Rooms (Premium) | Easy | sorted, check neighbors |
| 253 | Meeting Rooms II (Premium) | Medium | heap of end times |
| 435 | Non-overlapping Intervals | Medium | earliest end first (see Greedy) |
| 452 | Minimum Number of Arrows to Burst Balloons | Medium | same idea |
| 986 | Interval List Intersections | Medium | two pointers |
| 729 | My Calendar I | Medium | sorted list + bisect |
| 731 | My Calendar II | Medium | track double-booked ranges |
| 732 | My Calendar III | Hard | sweep line / segment tree |
| 1851 | Minimum Interval to Include Each Query | Hard | sort + heap |
| 228 | Summary Ranges | Easy | linear scan |
| 763 | Partition Labels | Medium | greedy (see Greedy) |
| 1094 | Car Pooling | Medium | difference array (see Arrays) |
| 1109 | Corporate Flight Bookings | Medium | difference array |

## Pitfalls

- Check whether intervals are closed or half-open. `[1, 3]` and `[3, 5]` touch at `3`, which decides between `<=` and `<`.
- Sort by start time for merging intervals, and sort by end time when maximizing non-overlapping intervals.
- Be careful not to mutate the input list when the problem expects a new list (or vice versa).
- In a sweep line where touching endpoints do not overlap, process `-1` (end) events before `+1` (start) events at the same timestamp.
- A heap-based room counter should only pop rooms whose end time is `<=` the next meeting's start time.

## Related notes

- [Greedy](15-greedy.md) for interval scheduling proofs.
- [Arrays & Hashing](01-arrays-and-hashing.md) for difference arrays.
- [Advanced Structures](21-advanced-data-structures.md) for segment trees when ranges change dynamically.
