# 09. Heaps (Priority Queue)

> A heap always keeps the smallest (or largest) item at the top in O(1), with O(log n) push and pop.

## Quick summary

- Python's `heapq` is a **min-heap** stored inside a normal list. For a max-heap, push negated values.
- "K largest" uses a min-heap of size `k`. "K smallest" uses a max-heap of size `k`.
- Keeping the heap bounded to size `k` gives O(n log k) time instead of O(n log n).
- Reach for a heap whenever you repeatedly need the best available item right now, such as merging, scheduling, Dijkstra, or maintaining a running median.

## Recognize it

- "k largest / smallest / closest / most frequent"
- "merge k sorted lists"
- "schedule", "priority", "next available", "processing order"
- "running median", "stream of numbers"
- Greedy problems where you pick the best available option at each step

## Core concepts

```python
import heapq

h = [5, 1, 8]
heapq.heapify(h)               # turn the list into a heap in place, O(n)
heapq.heappush(h, 3)           # push, O(log n)
smallest = heapq.heappop(h)    # pop the minimum, O(log n)
peek = h[0]                    # read the minimum without removing it, O(1)
heapq.heappushpop(h, 0)        # push then pop in one step
heapq.nlargest(2, h)           # 2 largest values, in order
heapq.nsmallest(2, h)          # 2 smallest values, in order
```

- For a max-heap, push `-x` and negate again when reading `-heapq.heappop(h)`.
- Tuple entries are compared left to right, so put the priority first. Add a tie-breaking counter `(priority, counter, item)` so Python never tries to compare unorderable payloads like `ListNode`.
- A heap is not fully sorted. Only `h[0]` is guaranteed to be the minimum.

## Templates

### 1. K largest with a heap of size k (#215)

```python
import heapq

def find_kth_largest(nums, k):
    heap = []                       # the k largest values seen so far
    for x in nums:
        heapq.heappush(heap, x)
        if len(heap) > k:
            heapq.heappop(heap)     # drop the smallest of k + 1 values
    return heap[0]                  # smallest of the k largest
```

### 2. K closest points (#973)

```python
import heapq

def k_closest(points, k):
    heap = []                       # (-squared distance, x, y), farthest first
    for x, y in points:
        d = x * x + y * y
        heapq.heappush(heap, (-d, x, y))
        if len(heap) > k:
            heapq.heappop(heap)     # evict the farthest point
    return [[x, y] for _, x, y in heap]
```

### 3. Top K frequent (#347)

```python
import heapq
from collections import Counter

def top_k_frequent(nums, k):
    heap = []                           # (frequency, value), lowest frequency first
    for v, freq in Counter(nums).items():
        heapq.heappush(heap, (freq, v))
        if len(heap) > k:
            heapq.heappop(heap)
    return [v for freq, v in heap]
```

### 4. Merge k sorted lists (#23)

```python
import heapq

def merge_k_lists(lists):
    heap = [(node.val, i, node) for i, node in enumerate(lists) if node]
    heapq.heapify(heap)                     # (value, list index, node)
    dummy = cur = ListNode()
    while heap:
        val, i, node = heapq.heappop(heap)
        cur.next = node                     # attach the smallest current head
        cur = node
        if node.next:
            heapq.heappush(heap, (node.next.val, i, node.next))
    return dummy.next
```

### 5. Two heaps for a running median (#295)

```python
import heapq

class MedianFinder:
    def __init__(self):
        self.low = []      # max-heap (negated) for the smaller half
        self.high = []     # min-heap for the larger half

    def addNum(self, num):
        heapq.heappush(self.low, -num)
        heapq.heappush(self.high, -heapq.heappop(self.low))   # move max of low to high
        if len(self.high) > len(self.low):
            heapq.heappush(self.low, -heapq.heappop(self.high))

    def findMedian(self):
        if len(self.low) > len(self.high):
            return -self.low[0]
        return (-self.low[0] + self.high[0]) / 2
```

### 6. Task Scheduler (#621)

```python
from collections import Counter

def least_interval(tasks, n):
    counts = Counter(tasks)
    most = max(counts.values())
    most_count = sum(1 for c in counts.values() if c == most)
    # (most - 1) full blocks of n + 1 slots, plus one slot for each top task
    return max(len(tasks), (most - 1) * (n + 1) + most_count)
```

### 7. Greedy with a max-heap (#871 Minimum Number of Refueling Stops)

```python
import heapq

def min_refuel_stops(target, start_fuel, stations):
    tank = start_fuel
    passed = []                       # max-heap of fuel from stations already passed
    stops = i = 0
    while tank < target:
        while i < len(stations) and stations[i][0] <= tank:   # newly reachable
            heapq.heappush(passed, -stations[i][1])
            i += 1
        if not passed:
            return -1                 # out of fuel before reaching target
        tank += -heapq.heappop(passed)   # take largest fuel seen so far
        stops += 1
    return stops
```

### 8. Heap of candidates with eviction (#630 Course Schedule III)

```python
import heapq

def schedule_course(courses):
    heap = []                         # courses taken so far, longest first (max-heap)
    time = 0
    for duration, last_day in sorted(courses, key=lambda c: c[1]):
        heapq.heappush(heap, -duration)
        time += duration
        if time > last_day:           # over deadline, drop the longest course taken
            time += heapq.heappop(heap)
    return len(heap)
```

## Problem list

| # | Problem | Difficulty | Idea |
|---|---|---|---|
| 703 | Kth Largest Element in a Stream | Easy | min-heap of size k |
| 1046 | Last Stone Weight | Easy | max-heap |
| 215 | Kth Largest Element in an Array | Medium | heap or quickselect |
| 347 | Top K Frequent Elements | Medium | Counter + heap or buckets |
| 692 | Top K Frequent Words | Medium | heap ordered by (frequency, word) |
| 973 | K Closest Points to Origin | Medium | max-heap of size k |
| 621 | Task Scheduler | Medium | formula or max-heap + cooldown queue |
| 355 | Design Twitter | Medium | merge k sorted feeds with a heap |
| 630 | Course Schedule III | Hard | greedy with a max-heap |
| 1834 | Single Threaded CPU | Medium | heap of available tasks |
| 1353 | Maximum Number of Events That Can Be Attended | Medium | heap of end days |
| 1962 | Remove Stones to Minimize the Total | Medium | max-heap |
| 1845 | Seat Reservation Manager | Medium | min-heap of free seats |
| 23 | Merge k Sorted Lists | Hard | heap of current heads |
| 378 | Kth Smallest Element in a Sorted Matrix | Medium | heap or binary search |
| 373 | Find K Pairs with Smallest Sums | Medium | heap of candidate pairs |
| 264 | Ugly Number II | Medium | heap or three pointers |
| 313 | Super Ugly Number | Medium | heap of (next value, prime index) |
| 295 | Find Median from Data Stream | Hard | two heaps |
| 480 | Sliding Window Median | Hard | two heaps + lazy deletion |
| 871 | Minimum Number of Refueling Stops | Hard | greedy with a max-heap |
| 1383 | Maximum Performance of a Team | Hard | sort by efficiency + heap of size k |
| 502 | IPO | Hard | two heaps |
| 743 | Network Delay Time | Medium | Dijkstra (see Graphs) |

## Pitfalls

- Forgetting to negate values when using `heapq` as a max-heap.
- Putting unorderable payloads (like nodes) in tuples without a unique tie-breaker such as a counter or list index.
- Pushing all `n` items when only `k` matter. Bounding the heap size keeps time at O(n log k).
- `heappushpop(h, x)` pushes `x` first and then pops the smallest, keeping size unchanged. Pushing and conditionally popping behaves differently.
- Remember the direction. A min-heap of size `k` keeps the `k` **largest** items, and a max-heap (negated) keeps the `k` **smallest**.
- With lazy deletion (like Sliding Window Median), keep popping stale items from the top before reading `heap[0]`.

## Related notes

- [Sorting](20-sorting.md) for quickselect to find top-K in O(n) average time.
- [Arrays & Hashing](01-arrays-and-hashing.md) for bucket sort by frequency.
- [Graphs](12-graphs.md) for Dijkstra's shortest path.
