class Solution:
    def findFarmland(self, land: list[list[int]]) -> list[list[int]]:
        r = len(land)
        c = len(land[0])

        done = [[False] * c for _ in range(r)]

        res = []
        for i in range(r):
            for j in range(c):
                if not done[i][j] and land[i][j] == 1:

                    cj = j
                    while cj < c and land[i][cj]:
                        cj += 1
                    cj -= 1

                    ci = i
                    while ci < r and land[ci][cj] == 1:
                        ci += 1
                    ci -= 1

                    res.append((i, j, ci, cj))
                    for ni in range(i, ci + 1):
                        for nj in range(j, cj + 1):
                            done[ni][nj] = True

        
        return res
        
