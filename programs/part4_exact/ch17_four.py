"""Four shops: every number of the running example of part four."""
# [data]
from itertools import combinations, permutations
import numpy as np
from scipy.optimize import linprog

XY = [(0, 0), (1, 3), (5, 2), (2, 2), (3, 6)]      # depot, shops 1..4
LOAD, Q, SHOPS = [0, 1, 2, 2, 4], 6, (1, 2, 3, 4)

def dist(a, b):
    return abs(XY[a][0] - XY[b][0]) + abs(XY[a][1] - XY[b][1])

def length(order):
    stops = (0,) + order + (0,)
    return sum(dist(a, b) for a, b in zip(stops, stops[1:]))

ROUTES = {s: min(length(p) for p in permutations(s))      # all 11 routes
          for k in SHOPS for s in combinations(SHOPS, k)
          if sum(LOAD[i] for i in s) <= Q}
# [/data]
# [loop]
def master(columns, cuts=()):
    """cuts: list of (coefficient of a route, right side), all of type >="""
    rows = [[-(i in s) for s in columns] for i in SHOPS]
    rows += [[-f(s) for s in columns] for f, _ in cuts]
    right = [-1] * 4 + [-b for _, b in cuts]
    res = linprog([ROUTES[s] for s in columns], A_ub=rows, b_ub=right,
                  method="highs-ds")
    if res.status:
        return None
    return res.fun, -res.ineqlin.marginals, dict(zip(columns, res.x))

def reduced(s, price, cuts=()):
    value = ROUTES[s] - sum(price[i - 1] for i in s)
    return value - sum(p * f(s) for p, (f, _) in zip(price[4:], cuts))

def generate(columns, cuts=(), allowed=lambda s: True, show=False):
    columns = [s for s in columns if allowed(s)]
    pool = [s for s in ROUTES if allowed(s)]
    while True:
        value, price, x = master(columns, cuts)
        best = min(pool, key=lambda s: (
            round(reduced(s, price, cuts), 9), s))
        gain = reduced(best, price, cuts)
        if show:
            shown = " ".join(f"{p:5.1f}" for p in price)
            print(f"{value:6.2f} | {shown} | {gain:6.2f}  {best}")
        if gain > -1e-7:
            return value, price, {s: v for s, v in x.items() if v > 1e-9}
        columns.append(best)
# [/loop]
if __name__ == "__main__":
    print(" value |   prices of shops 1 2 3 4 | best reduced cost, route")
    value, price, x = generate([(i,) for i in SHOPS], show=True)
    for s, v in x.items():
        print(s, "length", ROUTES[s], "share", round(v, 3))
