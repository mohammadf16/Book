"""Branching by hand: appointments, a ring, and many copies of a triangle."""
import numpy as np
from scipy.optimize import linprog

# [lp]
def relax(cost, rules):
    """cost: route -> km; rules: (group, 'one' or 'more')"""
    routes = list(cost)
    customers = sorted({i for r in routes for i in r})
    A = [[-float(i in r) for r in routes] for i in customers]
    b = [-1.0] * len(customers)
    for group, side in rules:                  # border 2, or at least 4
        row = [2.0 * bool(set(r) & set(group)) for r in routes]
        A.append(row if side == "one" else [-v for v in row])
        b.append(2.0 if side == "one" else -4.0)
    s = linprog([cost[r] for r in routes], A_ub=A, b_ub=b,
                method="highs-ds")
    price = -s.ineqlin.marginals
    price[len(customers):] *= [-1 if side == "one" else 1
                               for _, side in rules]
    return s.fun, dict(zip(routes, s.x)), price

# [tree]
def tree(cost, pairs, best=1e9, log=True):
    """best bound first; branch on the first pair with border 3"""
    nodes, count = [(0.0, [])], 0
    while nodes:
        low, rules = nodes.pop(nodes.index(min(nodes)))
        if low > best - 1e-9:
            break
        value, x, price = relax(cost, rules)
        count += 1
        if log:
            used = " ".join("".join(map(str, r)) + f"={v:g}"
                            for r, v in x.items() if v > 1e-9)
            print(f"  {rules}: {value:g}  {used}  prices {price.round(2)}")
        if value > best - 1e-9:
            continue
        for p in pairs:
            flow = sum(2 * v for r, v in x.items() if set(r) & set(p))
            if 2.001 < flow < 3.999:
                nodes += [(value, rules + [(p, "one")]),
                          (value, rules + [(p, "more")])]
                break
        else:
            best = min(best, value)
    return best, count

# [main]
if __name__ == "__main__":
    three = {(1,): 20, (2,): 20, (3,): 20,
             (1, 2): 22, (1, 3): 24, (2, 3): 27}
    print("three appointments")
    print(" ", tree(three, [(1, 2), (1, 3), (2, 3)]))
    ring = {(i,): 20 for i in range(1, 6)}
    ring |= {(1, 2): 22, (2, 3): 23, (3, 4): 24, (4, 5): 25, (1, 5): 26}
    print("ring")
    print(" ", tree(ring, [r for r in ring if len(r) == 2]))
    print("copies  root  optimum  nodes")
    for k in range(1, 8):
        many = {}
        for g in range(k):
            a, b, c = 3 * g, 3 * g + 1, 3 * g + 2
            many |= {(i,): 20 for i in (a, b, c)}
            many |= {(a, b): 22, (a, c): 22, (b, c): 22}
        best, count = tree(many, [r for r in many if len(r) == 2],
                           42 * k, False)
        print(f"{k:6d} {33 * k:5d} {best:8g} {count:6d}")
