"""Two streets and three appointments: small linear programs with cuts."""
import numpy as np
from scipy.optimize import linprog

# [main]
def solve(routes, cost, customers, cuts, vehicles=1):
    """cuts: (coefficient of a route, sense, right side); all duals"""
    A = [[-1.0] * len(routes)]                 # enough vehicles
    b = [-vehicles]
    for i in customers:                        # cover every customer
        A.append([-float(i in r) for r in routes])
        b.append(-1)
    for weight, sense, rhs in cuts:
        sign = -1 if sense == ">=" else 1
        A.append([sign * weight(r) for r in routes])
        b.append(sign * rhs)
    s = linprog(cost, A_ub=A, b_ub=b, method="highs-ds")
    used = ["".join(map(str, r)) + f"={x:g}"
            for r, x in zip(routes, s.x) if x > 1e-9]
    price = np.abs(s.ineqlin.marginals).round(2)
    return f"{s.fun:g}  {' '.join(used)}\n    prices {price}"

pairs = lambda S: [(a, b) for a in S for b in S if a < b]
near, far = (1, 2, 3), (4, 5, 6)
routes = [(i,) for i in near + far] + pairs(near) + pairs(far)
cost = [20 if len(r) == 1 else 22 for r in routes]
border = lambda S: (lambda r: 2 * bool(set(r) & set(S)))
two = [(border(near), ">=", 4), (border(far), ">=", 4)]
print("two streets, no cut   ", solve(routes, cost, near + far, [], 3))
print("two streets, both cuts", solve(routes, cost, near + far, two, 3))

routes = [(i,) for i in near] + pairs(near)
cost = [20 if len(r) == 1 else 22 for r in routes]
triple = (lambda r: len(set(r) & set(near)) // 2, "<=", 1)
print("appointments, no cut  ", solve(routes, cost, near, []))
print("appointments, triple  ", solve(routes, cost, near, [triple]))

ring = [(1, 2), (2, 3), (3, 4), (4, 5), (1, 5)]
routes = [(i,) for i in range(1, 6)] + ring
cost = [20 if len(r) == 1 else 22 for r in routes]
five = (lambda r: len(r) // 2, "<=", 2)
print("ring of five, no cut  ", solve(routes, cost, range(1, 6), []))
print("ring of five, cut     ", solve(routes, cost, range(1, 6), [five]))
