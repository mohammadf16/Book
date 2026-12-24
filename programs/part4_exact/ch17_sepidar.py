# [main]
import numpy as np
from scipy.optimize import linprog
from ch16_prices import ROUTES                 # stands in for the pricing

def master(columns):
    A = np.array([[i in s for s in columns] for i in range(1, 9)], float)
    res = linprog([ROUTES[s] for s in columns], A_ub=-A, b_ub=-np.ones(8),
                  method="highs-ds")
    return res.fun, [0] + list(-res.ineqlin.marginals), res.x

columns = [(i,) for i in range(1, 9)]          # one vehicle per customer
print("round  value  reduced   bound  new group")
for k in range(1, 100):
    value, u, x = master(columns)
    reduced, _, s = min((c - sum(u[i] for i in s), len(s), s)
                        for s, c in ROUTES.items())
    ratio = min(c / max(1e-9, sum(u[i] for i in s))
                for s, c in ROUTES.items())
    bound = value * min(1, ratio)
    print(f"{k:4d} {value:7.1f} {reduced:7.1f} {bound:8.1f}  {s}")
    if reduced > -1e-9:
        break
    columns.append(s)
print([s for s, v in zip(columns, x) if v > 1e-6], len(columns), "columns")
