# 02. Matrices (2D Arrays)

> A grid is an array of arrays. Most grid problems come down to choosing the traversal order, staying in bounds, and carrying the state you need.

## Quick summary

- `grid[r][c]` means row `r` (down) and column `c` (right), with dimensions `R, C = len(grid), len(grid[0])`.
- Visit neighbors using a direction list and an explicit bounds check.
- Many "in place" grid problems rely on one of a few tricks, such as using the first row and column as markers, or transposing and reversing.
- When a cell depends on neighbor answers, use a DP table (see [DP on grids](14-dp-2d-and-more.md)).
- When cells form connected regions like islands, treat the grid as a graph (see [Graphs](12-graphs.md)).

## Recognize it

- "m x n matrix", "grid", "board", "cell", "land", "island"
- "neighbors", "adjacent cells", "four directions", "surrounded"
- "in place", "O(1) extra memory"

## Core concepts

### Iteration and neighbors

```python
R, C = len(grid), len(grid[0])
for r in range(R):
    for c in range(C):
        cell = grid[r][c]

DIRS4 = ((1, 0), (-1, 0), (0, 1), (0, -1))            # down, up, right, left
DIRS8 = DIRS4 + ((1, 1), (1, -1), (-1, 1), (-1, -1))  # plus diagonals
for dr, dc in DIRS4:
    nr, nc = r + dr, c + dc
    if 0 <= nr < R and 0 <= nc < C:      # bounds check, where most grid bugs happen
        neighbor = grid[nr][nc]
```

### Whole-row and whole-column operations

```python
grid[0]                       # first row
[row[0] for row in grid]      # first column
row.reverse()                 # reverse a row in place
grid[r] = grid[r][::-1]       # reverse a row by replacing it
list(zip(*grid))              # transpose (rows come back as tuples)
grid.reverse()                # flips rows upside down (vertical flip)
max(sum(row) for row in grid)
```

### Coordinates and orientation

- In `(r, c)` coordinates with `r` going down and `c` going right, "right" is `c + 1` and "down" is `r + 1`.
- Rotate 90 degrees clockwise via `new[c][R - 1 - r] = old[r][c]`. For a square matrix in place, **transpose and then reverse each row**.
- Rotate 90 degrees counter-clockwise by transposing and then reversing the row order (`grid.reverse()`).
- Rotate 180 degrees by reversing the row order and reversing each row.
- Transpose swaps `(r, c)` with `(c, r)`. Only square matrices can be transposed in place.
- Cells on the same down-right diagonal share `r - c`, and cells on the same down-left diagonal share `r + c`.
- In a 9x9 Sudoku grid, cell `(r, c)` belongs to box `(r // 3, c // 3)`.

## Templates

### 1. Spiral traversal (#54)

```python
def spiral_order(matrix):
    res = []
    while matrix and matrix[0]:
        res += matrix.pop(0)                             # top row, left to right
        if matrix and matrix[0]:
            res += [row.pop() for row in matrix]         # right column, top to bottom
        if matrix and matrix[0]:
            res += matrix.pop()[::-1]                    # bottom row, right to left
        if matrix and matrix[0]:
            res += [row.pop(0) for row in matrix][::-1]   # left column, bottom to top
    return res
```

### 2. Rotate a square matrix 90 degrees clockwise in place (#48)

```python
def rotate(matrix):
    n = len(matrix)
    for r in range(n):
        for c in range(r + 1, n):
            matrix[r][c], matrix[c][r] = matrix[c][r], matrix[r][c]   # transpose
    for row in matrix:
        row.reverse()                                                # flip rows
```

### 3. Set Matrix Zeroes in O(1) space (#73)

```python
def set_zeroes(matrix):
    R, C = len(matrix), len(matrix[0])
    first_row_zero = any(matrix[0][c] == 0 for c in range(C))
    first_col_zero = any(matrix[r][0] == 0 for r in range(R))
    # Use the first row and column as flags for the rest of the matrix.
    for r in range(1, R):
        for c in range(1, C):
            if matrix[r][c] == 0:
                matrix[r][0] = 0
                matrix[0][c] = 0
    for r in range(1, R):
        for c in range(1, C):
            if matrix[r][0] == 0 or matrix[0][c] == 0:
                matrix[r][c] = 0
    if first_row_zero:
        matrix[0] = [0] * C
    if first_col_zero:
        for r in range(R):
            matrix[r][0] = 0
```

### 4. 2D prefix sums for region queries (#304)

```python
class NumMatrix:
    def __init__(self, matrix):
        R, C = len(matrix), len(matrix[0])
        self.pre = [[0] * (C + 1) for _ in range(R + 1)]
        for r in range(R):
            for c in range(C):
                p = self.pre
                p[r + 1][c + 1] = p[r][c + 1] + p[r + 1][c] - p[r][c] + matrix[r][c]

    def sumRegion(self, row1, col1, row2, col2):
        p = self.pre
        return p[row2 + 1][col2 + 1] - p[row1][col2 + 1] - p[row2 + 1][col1] + p[row1][col1]
```

### 5. 2D difference array (rectangle updates, one final read)

```python
def range_add(R, C, updates):
    """updates = [(r1, c1, r2, c2, v)], add v to every cell in the rectangle."""
    diff = [[0] * (C + 2) for _ in range(R + 2)]      # +2 padding avoids bound checks
    for r1, c1, r2, c2, v in updates:
        diff[r1][c1] += v
        diff[r1][c2 + 1] -= v
        diff[r2 + 1][c1] -= v
        diff[r2 + 1][c2 + 1] += v
    out = [[0] * C for _ in range(R)]
    for r in range(R):
        for c in range(C):
            d = diff[r][c]                            # 2D prefix sum of diff
            if r > 0:
                d += out[r - 1][c]
            if c > 0:
                d += out[r][c - 1]
            if r > 0 and c > 0:
                d -= out[r - 1][c - 1]
            out[r][c] = d
    return out
```

### 6. Flood fill on a connected region (#733)

```python
def flood_fill(image, sr, sc, color):
    R, C = len(image), len(image[0])
    old = image[sr][sc]
    if old == color:
        return image
    stack = [(sr, sc)]
    while stack:
        r, c = stack.pop()
        if 0 <= r < R and 0 <= c < C and image[r][c] == old:
            image[r][c] = color
            stack.extend(((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)))
    return image
```

### 7. Scan for region corners (#1992 Find All Groups of Farmland)

```python
def find_farmland(land):
    R, C = len(land), len(land[0])
    res = []
    for r in range(R):
        for c in range(C):
            # Top-left corner has farmland with no farmland above it or to its left.
            if land[r][c] == 1 and (r == 0 or land[r - 1][c] == 0) and (c == 0 or land[r][c - 1] == 0):
                r2 = r
                while r2 + 1 < R and land[r2 + 1][c] == 1:
                    r2 += 1
                c2 = c
                while c2 + 1 < C and land[r][c2 + 1] == 1:
                    c2 += 1
                res.append([r, c, r2, c2])
    return res
```

## Problem list

| # | Problem | Difficulty | Idea |
|---|---|---|---|
| 867 | Transpose Matrix | Easy | `zip(*matrix)` |
| 54 | Spiral Matrix | Medium | peel layers |
| 59 | Spiral Matrix II | Medium | same walk, write values |
| 48 | Rotate Image | Medium | transpose + reverse rows |
| 73 | Set Matrix Zeroes | Medium | first row/col as flags |
| 36 | Valid Sudoku | Medium | 27 hash sets |
| 118 | Pascal's Triangle | Easy | each entry is the sum of two above |
| 289 | Game of Life | Medium | encode the next state in a second bit |
| 1992 | Find All Groups of Farmland | Medium | scan for top-left corners (solved) |
| 733 | Flood Fill | Easy | DFS/BFS |
| 79 | Word Search | Medium | backtracking |
| 304 | Range Sum Query 2D - Immutable | Medium | 2D prefix sums |
| 74 | Search a 2D Matrix | Medium | binary search (see note 07) |
| 240 | Search a 2D Matrix II | Medium | start at a corner |
| 498 | Diagonal Traverse | Medium | walk diagonals, flip direction |
| 2133 | Check if Every Row and Column Contains All Numbers | Easy | sets per row/column |
| 861 | Score After Flipping Matrix | Medium | greedy row/column flips |

## Pitfalls

- `matrix[0]` is a row, and `matrix[0][0]` is a single cell.
- `grid = [[0] * C] * R` creates `R` references to the **same** row. Always use `[[0] * C for _ in range(R)]`.
- Bounds checks use `< R`, never `<= R`.
- When updating cells in place while later cells still need the old values (like Game of Life), write to a copy or encode both states in the integer.
- Calling `len(grid[0])` on an empty matrix crashes, so check `if not grid or not grid[0]` first.
- `grid2 = grid` only copies the reference. Use `copy.deepcopy(grid)` or `[row[:] for row in grid]`.

## Related notes

- [Graphs](12-graphs.md) for islands, connected regions, and multi-source BFS on a grid.
- [DP on grids](14-dp-2d-and-more.md) for #62 Unique Paths, #64 Minimum Path Sum, #221 Maximal Square, and #2088.
- [Binary Search](07-binary-search.md) for #74 and #240.
