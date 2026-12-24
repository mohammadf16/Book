# [main]
from scipy.optimize import linear_sum_assignment

COST = [[8, 5, 9, 7], [6, 2, 7, 4], [7, 6, 8, 3], [5, 4, 6, 6]]
rows, cols = linear_sum_assignment(COST)
print([(int(i) + 1, int(j) + 1) for i, j in zip(rows, cols)])
print("cost", sum(COST[i][j] for i, j in zip(rows, cols)))

u, v = [7, 4, 5, 4], [1, -2, 2, -2]           # duals from the hand solution
slack = [[COST[i][j] - u[i] - v[j] for j in range(4)] for i in range(4)]
print("slack", slack)
print("all >= 0:", min(map(min, slack)) >= 0, " bound", sum(u) + sum(v))
# [/main]
