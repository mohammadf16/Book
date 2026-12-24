import random
from math import hypot
import pulp

# [lagrange]
def lagrangian(f, c, steps=300):
    """f[s]: opening cost, c[s][i]: cost of serving i from s"""
    S, C = range(len(f)), range(len(c[0]))
    u = [sorted(c[s][i] for s in S)[1] for i in C]
    lower, upper, plan, theta, stall = -1e9, 1e9, None, 1.5, 0
    for _ in range(steps):
        gain = [f[s] + sum(min(0, c[s][i] - u[i]) for i in C) for s in S]
        is_open = [s for s in S if gain[s] < 0] or [gain.index(min(gain))]
        value = sum(u) + sum(min(0, g) for g in gain)
        cost = (sum(f[s] for s in is_open)     # repair: nearest open site
                + sum(min(c[s][i] for s in is_open) for i in C))
        if cost < upper:
            upper, plan = cost, is_open
        if value > lower + 1e-6:
            lower, stall = value, 0
        else:
            stall += 1
            if stall == 10:
                theta, stall = theta / 2, 0
        g = [1 - sum(gain[s] < 0 and c[s][i] < u[i] for s in S) for i in C]
        norm = sum(x * x for x in g)
        if norm == 0 or upper - lower < 1e-6:
            break
        u = [a + theta * (upper - value) / norm * b for a, b in zip(u, g)]
    return lower, upper, plan

# [main]
print(lagrangian([9, 5, 9], [[9, 5, 3, 8, 7], [9, 9, 4, 3, 9],
                             [2, 7, 7, 6, 4]]))

def optimum(f, c):
    S, C = range(len(f)), range(len(c[0]))
    m = pulp.LpProblem("ufl", pulp.LpMinimize)
    y = pulp.LpVariable.dicts("y", S, 0, 1, "Binary")
    x = pulp.LpVariable.dicts("x", (S, C), 0, 1)
    m += (pulp.lpSum(f[s] * y[s] for s in S)
          + pulp.lpSum(c[s][i] * x[s][i] for s in S for i in C))
    for i in C:
        m += pulp.lpSum(x[s][i] for s in S) == 1
        for s in S:
            m += x[s][i] <= y[s]
    m.solve(pulp.PULP_CBC_CMD(msg=0))
    return pulp.value(m.objective)

for seed in (1, 2, 3):
    rng = random.Random(seed)
    site = [(rng.random() * 100, rng.random() * 100) for _ in range(30)]
    cust = [(rng.random() * 100, rng.random() * 100) for _ in range(120)]
    f = [rng.randint(150, 350) for _ in site]
    c = [[hypot(a - x, b - y) for x, y in cust] for a, b in site]
    low, up, plan = lagrangian(f, c)
    print(f"seed {seed}: lower {low:.1f} upper {up:.1f} "
          f"gap {100 * (up - low) / up:.2f}% optimum {optimum(f, c):.1f}")
