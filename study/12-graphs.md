# 12. Graphs

> A set of nodes (vertices) connected by edges. Grids, networks, dependencies, and trees are all graphs (a tree is simply a graph with no cycles).

## Quick summary

- Store a graph as an adjacency list `adj[node] = [neighbors]`. For a grid, compute the 4 or 8 adjacent cells directly.
- Traverse with **BFS** (queue for shortest paths in unweighted graphs) or **DFS** (recursion or stack to explore an entire component). Always keep a `visited` set.
- Count or explore connected components by running BFS/DFS from each unvisited node, or use **Union-Find**.
- For directed dependencies with an ordering, use **topological sort** (Kahn's algorithm or DFS colors).
- For weighted shortest paths, use **Dijkstra** (non-negative weights) or **Bellman-Ford** (negative weights or stop limits).

## Recognize it

- "grid", "island", "region", "connected", "provinces", "network", "friend circles"
- "prerequisites", "can all courses be finished", "order of tasks", "dependencies"
- "shortest path", "minimum steps", "minimum cost", "cheapest"

## Core concepts

### Representations

```python
from collections import defaultdict, deque

n = 5                                   # nodes are 0 .. n - 1
edges = [(0, 1), (1, 2), (2, 0), (3, 4)]
adj = defaultdict(list)
for u, v in edges:
    adj[u].append(v)
    adj[v].append(u)                    # undirected, add both directions

adj_lists = [[] for _ in range(n)]      # same with plain lists
```

### BFS and DFS

```python
def bfs(start):
    q = deque([start])
    visited = {start}
    while q:
        node = q.popleft()
        for nxt in adj[node]:
            if nxt not in visited:
                visited.add(nxt)          # mark when enqueuing, not when popping
                q.append(nxt)

def dfs(node, visited):
    visited.add(node)
    for nxt in adj[node]:
        if nxt not in visited:
            dfs(nxt, visited)
```

- BFS finds the shortest path by edge count in any unweighted graph.
- DFS fits exploring whole regions, enumerating paths, and topological ordering.
- On large inputs like a 300 x 300 grid, prefer iterative DFS with an explicit stack so deep recursion cannot hit the recursion limit.

### Grids are graphs

Each cell `(r, c)` is a node, and edges connect adjacent cells, so no adjacency list is needed. "Islands" are connected components of 1s. Multi-source BFS starts with all sources in the queue at once to find the shortest distance from any source.

### Union-Find (Disjoint Set Union, DSU)

DSU tracks which items belong to the same group in almost O(1) time per operation using path compression and union by rank. Reach for it when edges arrive dynamically and you need to ask "are these connected?", "how many components exist?", or "is this edge redundant?".

### Topological sort

In a directed dependency graph (`u` must come before `v`), repeatedly pop any node with in-degree `0` (Kahn's algorithm). If fewer than `n` nodes are processed, the graph contains a cycle.

### Shortest paths

| Situation | Algorithm | Cost |
|---|---|---|
| Unweighted | BFS | O(V + E) |
| Non-negative weights | Dijkstra (heap) | O((V + E) log V) |
| Weights 0 or 1 only | 0-1 BFS (deque) | O(V + E) |
| Negative edges possible | Bellman-Ford | O(V * E) |
| At most k edges or stops | Bellman-Ford for k + 1 rounds | O(k * E) |

## Templates

### 1. Connected components on a grid (#200 Number of Islands)

```python
def num_islands(grid):
    R, C = len(grid), len(grid[0])
    seen = [[False] * C for _ in range(R)]

    def dfs(r, c):
        stack = [(r, c)]
        while stack:
            r, c = stack.pop()
            if 0 <= r < R and 0 <= c < C and grid[r][c] == "1" and not seen[r][c]:
                seen[r][c] = True
                stack.extend(((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)))

    count = 0
    for r in range(R):
        for c in range(C):
            if grid[r][c] == "1" and not seen[r][c]:
                dfs(r, c)
                count += 1
    return count
```

### 2. Multi-source BFS (#994 Rotting Oranges)

```python
from collections import deque

def oranges_rotting(grid):
    R, C = len(grid), len(grid[0])
    q = deque()
    fresh = 0
    for r in range(R):
        for c in range(C):
            if grid[r][c] == 2:
                q.append((r, c))
            elif grid[r][c] == 1:
                fresh += 1
    minutes = 0
    while q and fresh:
        minutes += 1
        for _ in range(len(q)):                     # one BFS layer equals one minute
            r, c = q.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < R and 0 <= nc < C and grid[nr][nc] == 1:
                    grid[nr][nc] = 2
                    fresh -= 1
                    q.append((nr, nc))
    return minutes if fresh == 0 else -1
```

### 3. Clone a graph with a visited map (#133 Clone Graph)

```python
from collections import deque

def clone_graph(node):
    if not node:
        return None
    clones = {node: Node(node.val)}      # original -> copy (LeetCode uses class Node)
    q = deque([node])
    while q:
        cur = q.popleft()
        for nb in cur.neighbors:
            if nb not in clones:
                clones[nb] = Node(nb.val)
                q.append(nb)
            clones[cur].neighbors.append(clones[nb])
    return clones[node]
```

### 4. Topological sort with Kahn's algorithm (#207 Course Schedule)

```python
from collections import deque

def can_finish(num_courses, prerequisites):
    adj = [[] for _ in range(num_courses)]
    indegree = [0] * num_courses
    for course, pre in prerequisites:
        adj[pre].append(course)           # pre -> course
        indegree[course] += 1
    q = deque(i for i in range(num_courses) if indegree[i] == 0)
    done = 0
    while q:
        course = q.popleft()
        done += 1
        for nxt in adj[course]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                q.append(nxt)
    return done == num_courses            # a cycle leaves courses unreachable
```

### 5. Cycle detection in a directed graph (#207 alternative)

```python
def has_cycle(n, adj):
    state = [0] * n                       # 0 = new, 1 = on current path, 2 = done

    def dfs(u):
        state[u] = 1
        for v in adj[u]:
            if state[v] == 1:
                return True               # back-edge to current path means a cycle
            if state[v] == 0 and dfs(v):
                return True
        state[u] = 2
        return False

    return any(state[u] == 0 and dfs(u) for u in range(n))
```

### 6. Union-Find (#547 Number of Provinces)

```python
class DSU:
    def __init__(self, n):
        self.parent = list(range(n))
        self.rank = [0] * n
        self.components = n

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]   # path halving
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False                  # already connected, redundant edge
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra               # attach smaller tree under larger one
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        self.components -= 1
        return True

def find_circle_num(is_connected):
    n = len(is_connected)
    dsu = DSU(n)
    for i in range(n):
        for j in range(i + 1, n):
            if is_connected[i][j]:
                dsu.union(i, j)
    return dsu.components
```

### 7. Dijkstra (#743 Network Delay Time)

```python
import heapq
from collections import defaultdict

def network_delay_time(times, n, k):
    adj = defaultdict(list)
    for u, v, w in times:
        adj[u].append((v, w))
    dist = {}
    heap = [(0, k)]                       # (distance from k, node)
    while heap:
        d, node = heapq.heappop(heap)
        if node in dist:
            continue                      # already settled with a shorter distance
        dist[node] = d
        for nxt, w in adj[node]:
            if nxt not in dist:
                heapq.heappush(heap, (d + w, nxt))
    return max(dist.values()) if len(dist) == n else -1
```

### 8. Bellman-Ford limited to k stops (#787 Cheapest Flights Within K Stops)

```python
def find_cheapest_price(n, flights, src, dst, k):
    INF = float("inf")
    prices = [INF] * n                    # cheapest price using current number of edges
    prices[src] = 0
    for _ in range(k + 1):                # at most k + 1 edges
        new = prices[:]                   # copy so we only use previous round
        for u, v, w in flights:
            if prices[u] + w < new[v]:
                new[v] = prices[u] + w
        prices = new
    return prices[dst] if prices[dst] != INF else -1
```

### 9. Minimum spanning tree with Prim's algorithm (#1584)

```python
import heapq

def min_cost_connect_points(points):
    n = len(points)
    in_tree = [False] * n
    cheapest = [float("inf")] * n          # cheapest edge joining each node to tree
    cheapest[0] = 0
    total = 0
    heap = [(0, 0)]
    while heap:
        d, u = heapq.heappop(heap)
        if in_tree[u]:
            continue
        in_tree[u] = True                  # add u to the tree
        total += d
        for v in range(n):
            if not in_tree[v]:
                w = abs(points[u][0] - points[v][0]) + abs(points[u][1] - points[v][1])
                if w < cheapest[v]:
                    cheapest[v] = w
                    heapq.heappush(heap, (w, v))
    return total
```

## Problem list

| # | Problem | Difficulty | Idea |
|---|---|---|---|
| 733 | Flood Fill | Easy | DFS/BFS |
| 841 | Keys and Rooms | Easy | DFS |
| 997 | Find the Town Judge | Easy | in/out degrees |
| 1791 | Find Center of Star Graph | Easy | degree counting |
| 1971 | Find if Path Exists in Graph | Easy | DSU or BFS |
| 200 | Number of Islands | Medium | DFS/BFS per component |
| 695 | Max Area of Island | Medium | DFS size |
| 130 | Surrounded Regions | Medium | BFS from the border |
| 1254 | Number of Closed Islands | Medium | same |
| 417 | Pacific Atlantic Water Flow | Medium | BFS/DFS from both oceans |
| 542 | 01 Matrix | Medium | multi-source BFS |
| 994 | Rotting Oranges | Medium | multi-source BFS |
| 1091 | Shortest Path in Binary Matrix | Medium | BFS with 8 directions |
| 1926 | Nearest Exit from Entrance in Maze | Medium | BFS |
| 133 | Clone Graph | Medium | visited map original -> copy |
| 797 | All Paths From Source to Target | Medium | DFS, list every path |
| 1557 | Minimum Number of Vertices to Reach All Nodes | Medium | nodes with in-degree 0 |
| 399 | Evaluate Division | Medium | weighted graph, BFS/DFS |
| 1466 | Reorder Routes to Make All Paths Lead to the City Zero | Medium | DFS with edge directions |
| 207 | Course Schedule | Medium | topological sort |
| 210 | Course Schedule II | Medium | topological sort |
| 802 | Find Eventual Safe States | Medium | reverse graph or colors |
| 547 | Number of Provinces | Medium | DSU or DFS |
| 684 | Redundant Connection | Medium | DSU |
| 947 | Most Stones Removed with Same Row or Column | Medium | DSU over rows and columns |
| 721 | Accounts Merge | Medium | DSU over emails |
| 959 | Regions Cut by Slashes | Medium | DSU on split cells |
| 1319 | Number of Operations to Make Network Connected | Medium | components - 1 |
| 1202 | Smallest String With Swaps | Medium | DSU grouping |
| 743 | Network Delay Time | Medium | Dijkstra |
| 1631 | Path With Minimum Effort | Medium | Dijkstra / DSU / binary search |
| 1584 | Min Cost to Connect All Points | Medium | MST (Prim) |
| 787 | Cheapest Flights Within K Stops | Medium | Bellman-Ford limited |
| 1293 | Shortest Path in a Grid with Obstacles Elimination | Hard | BFS on state `(r, c, k)` |
| 778 | Swim in Rising Water | Hard | Dijkstra or binary search |
| 882 | Reachable Nodes In Subdivided Graph | Hard | Dijkstra |
| 685 | Redundant Connection II | Hard | DSU with an in-degree check |

## Pitfalls

- Missing a `visited` set causes infinite loops or exponential blowups.
- In BFS, mark nodes as visited when you **enqueue** them, not when you pop them, or the same node can enter the queue many times.
- Check whether edges are directed or undirected before adding both directions.
- LeetCode island grids use **strings** `"1"` and `"0"`, not integers.
- Deep recursion on large grids can hit Python's recursion limit, so use an explicit stack.
- In step-limited Bellman-Ford, update into a copy of the previous round's array so one pass never chains multiple edges.
- In Union-Find, always call `find(x)` instead of reading `parent[x]` directly.

## Related notes

- [Trees](08-trees.md) since a tree is a connected acyclic graph.
- [Heaps](09-heaps.md) for how Dijkstra and Prim use a min-heap.
- [Matrices](02-matrices.md) for grid traversal basics.
- [Backtracking](11-backtracking.md) for Word Search.
