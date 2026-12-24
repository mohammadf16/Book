# [main]
from itertools import product
import numpy as np
from scipy.optimize import linprog, milp, LinearConstraint

STOCK, SIZE, NEED = 9, [5, 4, 2], [6, 17, 7]

def master(patterns):
    A = np.array(patterns).T
    res = linprog(np.ones(len(patterns)), A_ub=-A, b_ub=-np.array(NEED),
                  method="highs-ds")
    return res.fun, -res.ineqlin.marginals, res.x

def best_pattern(price):
    """unbounded knapsack: best[s] = (value, pattern) within length s"""
    best = [(0.0, (0,) * len(SIZE))]
    for s in range(1, STOCK + 1):
        options = [best[s - 1]]
        for i, w in enumerate(SIZE):
            if w <= s:
                v, p = best[s - w]
                p = p[:i] + (p[i] + 1,) + p[i + 1:]
                options.append((v + price[i], p))
        best.append(max(options, key=lambda o: o[0]))
    return best[STOCK]

patterns = [(1, 0, 0), (0, 2, 0), (0, 0, 4)]
while True:
    value, price, x = master(patterns)
    worth, new = best_pattern(price)
    print(f"bars {value:.2f}  prices {np.round(price, 2)}  best {new}"
          f" worth {worth:.2f}  bound {value / max(1, worth):.2f}")
    if worth <= 1 + 1e-9:
        break
    patterns.append(new)

full = [p for p in product(range(2), range(3), range(5))
        if 0 < sum(a * b for a, b in zip(p, SIZE)) <= STOCK]
for name, pats in (("generated", patterns), ("all", full)):
    res = milp(np.ones(len(pats)), integrality=np.ones(len(pats)),
               constraints=LinearConstraint(np.array(pats).T, NEED, np.inf))
    print(name, len(pats), "patterns, whole bars:", round(res.fun))
