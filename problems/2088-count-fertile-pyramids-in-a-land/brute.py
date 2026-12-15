import random


def brute(grid: list[list[int]]) -> int:
    m, n = len(grid), len(grid[0])

    def count(g):
        total = 0
        for r in range(m):
            for c in range(n):
                h = 1
                while True:
                    i = r + h
                    if i >= m:
                        break
                    lo, hi = c - h, c + h
                    if lo < 0 or hi >= n or not all(g[i][j] for j in range(lo, hi + 1)) or not g[r][c]:
                        break
                    total += 1
                    h += 1
        return total

    return count(grid) + count(grid[::-1])


def generate_input(rng: random.Random):
    m, n = rng.randint(1, 8), rng.randint(1, 8)
    grid = [[rng.randint(0, 1) for _ in range(n)] for _ in range(m)]
    return (grid,)


def generate_max_input():
    return ([[1] * 316 for _ in range(316)],)
