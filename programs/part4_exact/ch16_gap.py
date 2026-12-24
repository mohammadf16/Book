# [main]
from fractions import Fraction
from itertools import combinations

LOAD, CAP = [2, 4, 5, 6], 9
COST = [[14, 9, 9, 14], [12, 10, 5, 8]]        # van x order

def packs():
    return [s for r in range(5) for s in combinations(range(4), r)
            if sum(LOAD[i] for i in s) <= CAP]

def lagrange(u):
    """price u[i] for serving order i; each van picks its best pack"""
    value, chosen = sum(u), []
    for cost in COST:
        s = min(packs(), key=lambda s: (sum(cost[i] - u[i] for i in s), s))
        value += sum(cost[i] - u[i] for i in s)
        chosen.append(s)
    return value, chosen

upper = 38                                     # plan (2,3) and (1,4)
u = [min(c) for c in zip(*COST)]
while True:
    value, chosen = lagrange(u)
    g = [1 - sum(i in s for s in chosen) for i in range(4)]
    print([int(x) for x in u], [[i + 1 for i in s] for s in chosen],
          "bound", value, "missing", g)
    if value == upper or not any(g):
        break
    step = Fraction(upper - value, sum(x * x for x in g))
    u = [a + step * b for a, b in zip(u, g)]
