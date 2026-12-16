# 22. Design Problems

> Build a small class around a set of operations. The main question is always which combination of data structures gives the target speed for every operation.

## Quick summary

- Look at the time complexity required for each method. O(1) lookup points to a hash map, O(1) min or max points to an extra stack or heap, and ordered queries point to `bisect` or `SortedList`.
- Most design problems pair two simple structures, such as a hash map plus doubly linked list (LRU), hash map plus array (O(1) random access), or queue rotation (stack).
- On LeetCode, never rename the class, constructor arguments, or method names (such as `getMin` in camelCase) because the judge calls those exact names.

## Templates

### 1. LRU Cache (#146)

```python
class LRUCache:
    class Node:
        __slots__ = ("key", "value", "prev", "next")

        def __init__(self, key=0, value=0):
            self.key, self.value = key, value
            self.prev = self.next = None

    def __init__(self, capacity):
        self.capacity = capacity
        self.cache = {}                                   # key -> node
        self.head, self.tail = self.Node(), self.Node()   # sentinels
        self.head.next, self.tail.prev = self.tail, self.head

    def _remove(self, node):
        node.prev.next, node.next.prev = node.next, node.prev

    def _add_front(self, node):                     # right after head = most recent
        node.next, node.prev = self.head.next, self.head
        self.head.next.prev = node
        self.head.next = node

    def get(self, key):
        if key not in self.cache:
            return -1
        node = self.cache[key]
        self._remove(node)
        self._add_front(node)
        return node.value

    def put(self, key, value):
        if key in self.cache:
            node = self.cache[key]
            node.value = value
            self._remove(node)
        else:
            node = self.Node(key, value)
            self.cache[key] = node
            if len(self.cache) > self.capacity:
                oldest = self.tail.prev               # evict least recently used
                self._remove(oldest)
                del self.cache[oldest.key]
        self._add_front(node)
```

### 2. Min Stack (#155)

```python
class MinStack:
    def __init__(self):
        self.stack = []                 # (value, minimum at this stack depth)

    def push(self, val):
        if not self.stack:
            self.stack.append((val, val))
        else:
            self.stack.append((val, min(val, self.stack[-1][1])))

    def pop(self):
        self.stack.pop()

    def top(self):
        return self.stack[-1][0]

    def getMin(self):
        return self.stack[-1][1]
```

### 3. Stack using one queue (#225)

```python
from collections import deque

class MyStack:
    def __init__(self):
        self.q = deque()

    def push(self, x):
        self.q.append(x)
        for _ in range(len(self.q) - 1):      # rotate newest item to the front
            self.q.append(self.q.popleft())

    def pop(self):
        return self.q.popleft()

    def top(self):
        return self.q[0]

    def empty(self):
        return not self.q
```

### 4. Time Based Key-Value Store (#981)

```python
from bisect import bisect_right

class TimeMap:
    def __init__(self):
        self.data = {}                  # key -> ([timestamps], [values])

    def set(self, key, value, timestamp):
        times, values = self.data.setdefault(key, ([], []))
        times.append(timestamp)
        values.append(value)

    def get(self, key, timestamp):
        if key not in self.data:
            return ""
        times, values = self.data[key]
        i = bisect_right(times, timestamp)     # first entry strictly after timestamp
        return values[i - 1] if i else ""      # latest entry at or before timestamp
```

### 5. Browser History (#1472)

```python
class BrowserHistory:
    def __init__(self, homepage):
        self.pages = [homepage]
        self.cur = 0

    def visit(self, url):
        self.cur += 1
        self.pages[self.cur:] = [url]          # drop forward history

    def back(self, steps):
        self.cur = max(0, self.cur - steps)
        return self.pages[self.cur]

    def forward(self, steps):
        self.cur = min(len(self.pages) - 1, self.cur + steps)
        return self.pages[self.cur]
```

### 6. LFU Cache (#460)

```python
from collections import OrderedDict, defaultdict

class LFUCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self.values = {}                            # key -> value
        self.freq = {}                              # key -> use count
        self.buckets = defaultdict(OrderedDict)     # use count -> keys (oldest first)
        self.min_freq = 0

    def _touch(self, key):
        """Move key from its frequency bucket to the next one."""
        f = self.freq[key]
        del self.buckets[f][key]
        if not self.buckets[f]:
            del self.buckets[f]
            if self.min_freq == f:
                self.min_freq += 1
        self.freq[key] = f + 1
        self.buckets[f + 1][key] = None             # newest in that bucket

    def get(self, key):
        if key not in self.values:
            return -1
        self._touch(key)
        return self.values[key]

    def put(self, key, value):
        if self.capacity <= 0:
            return
        if key in self.values:
            self.values[key] = value
            self._touch(key)
            return
        if len(self.values) >= self.capacity:
            oldest, _ = self.buckets[self.min_freq].popitem(last=False)
            del self.values[oldest]
            del self.freq[oldest]
        self.values[key] = value
        self.freq[key] = 1
        self.buckets[1][key] = None
        self.min_freq = 1
```

### 7. Seat reservation (#1845)

```python
import heapq

class SeatManager:
    def __init__(self, n):
        self.seats = list(range(1, n + 1))     # already a valid min-heap
        heapq.heapify(self.seats)

    def reserve(self):
        return heapq.heappop(self.seats)

    def unreserve(self, seat_number):
        heapq.heappush(self.seats, seat_number)
```

### 8. Hash set with buckets (#705 Design HashSet)

```python
class MyHashSet:
    def __init__(self):
        self.size = 1009                      # prime size spreads keys better
        self.buckets = [[] for _ in range(self.size)]

    def _bucket(self, key):
        return self.buckets[key % self.size]

    def add(self, key):
        bucket = self._bucket(key)
        if key not in bucket:
            bucket.append(key)

    def remove(self, key):
        bucket = self._bucket(key)
        if key in bucket:
            bucket.remove(key)

    def contains(self, key):
        return key in self._bucket(key)
```

## Problem list

| # | Problem | Difficulty | Idea |
|---|---|---|---|
| 225 | Implement Stack using Queues | Easy | one queue, rotate on push |
| 232 | Implement Queue using Stacks | Easy | input stack + output stack |
| 705 | Design HashSet | Easy | buckets |
| 706 | Design HashMap | Easy | buckets of key/value pairs |
| 933 | Number of Recent Calls | Easy | deque of the last 3000 ms |
| 1603 | Design Parking System | Easy | counters |
| 208 | Implement Trie (Prefix Tree) | Medium | trie |
| 211 | Design Add and Search Words Data Structure | Medium | trie |
| 707 | Design Linked List | Medium | linked list with a sentinel |
| 622 | Design Circular Queue | Medium | fixed array + head/tail |
| 641 | Design Circular Deque | Medium | same |
| 146 | LRU Cache | Medium | hash map + doubly linked list |
| 173 | Binary Search Tree Iterator | Medium | controlled in-order (see Trees) |
| 981 | Time Based Key-Value Store | Medium | hash map + bisect |
| 1146 | Snapshot Array | Medium | history per cell + bisect |
| 1396 | Design Underground System | Medium | totals and counts per route |
| 1472 | Design Browser History | Medium | array + pointer |
| 1845 | Seat Reservation Manager | Medium | min-heap |
| 2353 | Design Food Rating System | Medium | sorted set per cuisine |
| 355 | Design Twitter | Medium | heap merge (see Heaps) |
| 295 | Find Median from Data Stream | Hard | two heaps (see Heaps) |
| 460 | LFU Cache | Hard | hash map + frequency buckets |
| 895 | Maximum Frequency Stack | Hard | one stack per frequency |
| 432 | All O(1) Data Structure | Hard | buckets by count |
| 1206 | Design Skiplist | Hard | levels with skip pointers |

## Pitfalls

- Always match LeetCode's exact method signatures, including camelCase names like `getMin`.
- In LRU and LFU caches, `get` returns `-1` for a missing key rather than raising `KeyError`.
- In LRU Cache, `put` on an existing key updates its value and moves it to the front without evicting anything.
- In a circular buffer array of capacity `size`, distinguish full from empty using `(tail + 1) % size == head` (keeping one slot unused) or a separate `count` field.
- Always guard edge cases like `capacity == 0` or calling operations on an empty structure.

## Related notes

- [Heaps](09-heaps.md) for running median, task scheduling, and Design Twitter.
- [Advanced Structures](21-advanced-data-structures.md) for random picks and ordered sets.
- [Linked List](06-linked-list.md) for the doubly linked list behind an LRU cache.
