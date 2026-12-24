# [main]
import numpy as np
from scipy.optimize import linprog
from sepidar import DEMAND, CAPACITY, READY, DUE, SPEED, SERVICE, dist

N = range(1, 9)
TRAVEL = [[dist(i, j) / SPEED + (SERVICE if i else 0) for j in range(9)]
          for i in range(9)]

def price(u, stats):
    """labels: cost, time, load, customers seen or out of reach"""
    todo, kept, best = [(0.0, 0.0, 0, 0, frozenset(), ())], {}, []
    while todo:
        k = min(range(len(todo)), key=lambda k: todo[k][:3])
        t, c, load, i, seen, path = todo.pop(k)
        if i:
            if any(tt <= t and cc <= c + 1e-9 and ll <= load and s <= seen
                   for tt, cc, ll, s in kept.get(i, [])):
                continue
            kept.setdefault(i, []).append((t, c, load, seen))
            if t + TRAVEL[i][0] <= DUE[0]:
                best.append((c + dist(i, 0), path))
        stats[0] += 1
        for j in N:
            start = max(READY[j], t + TRAVEL[i][j])
            if j in seen or start > DUE[j] or load + DEMAND[j] > CAPACITY:
                continue
            gone = {k for k in N if start + TRAVEL[j][k] > DUE[k]
                    or load + DEMAND[j] + DEMAND[k] > CAPACITY}
            todo.append((start, c + dist(i, j) - u[j], load + DEMAND[j], j,
                         frozenset(seen | gone | {j}), path + (j,)))
    return sorted(best)

def length(p):
    return sum(dist(a, b) for a, b in zip((0,) + p, p + (0,)))

columns = [(i,) for i in N]
for k in range(1, 50):
    A = np.array([[p.count(i) for p in columns] for i in N], float)
    lp = linprog([length(p) for p in columns], A_ub=-A, b_ub=-np.ones(8),
                 method="highs-ds")
    stats = [0]
    routes = price([0] + list(-lp.ineqlin.marginals), stats)
    print(f"{k:2d} value {lp.fun:6.1f}  reduced {routes[0][0]:6.1f}"
          f"  labels {stats[0]:3d}  {routes[0][1]}")
    new = [p for c, p in routes[:5] if c < -1e-9]
    if not new:
        break
    columns += new
print([(p, round(float(x), 2)) for p, x in zip(columns, lp.x) if x > 1e-6])
