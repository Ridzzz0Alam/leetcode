class Solution:
    def countPyramids(self, grid: list[list[int]]) -> int:
        def f(grid):
            r = len(grid)
            c = len(grid[0])

            dp1 = [[0] * (c + 1) for _ in range(r + 1)]

            dp2 = [[0] * (c + 1) for _ in range(r + 1)]
            count = 0

            for x in range(r):
                for y in range(c):
                    if grid[x][y] == 1:
                        dp1[x + 1][y + 1] = 1

                        if dp1[x][y + 1] and dp1[x + 1][y]:
                            dp1[x + 1][y + 1] = min(dp1[x][y + 1], dp1[x + 1][y]) + 1

                for y in range(c - 1, -1, -1):
                    if grid[x][y] == 1:
                        dp2[x + 1][y] = 1

                        if dp2[x + 1][y + 1] and dp2[x][y]:
                            dp2[x + 1][y] = min(dp2[x + 1][y + 1], dp2[x][y]) + 1
                            count += min(dp1[x + 1][y + 1], dp2[x + 1][y]) - 1

            return count

        r = f(grid)
        grid.reverse()
        r += f(grid)
        return r
