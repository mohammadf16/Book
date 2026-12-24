# [main]
import math
import pulp
from itertools import combinations, permutations

def bound(n, d, q, Q, K, kind):
    V = range(1, n)
    A = [(i, j) for i in range(n) for j in range(n) if i != j]
    m = pulp.LpProblem("bound", pulp.LpMinimize)
    x = pulp.LpVariable.dicts("x", A, 0, 1)
    m += pulp.lpSum(d(i, j) * x[i, j] for i, j in A)
    for v in range(n):
        m += pulp.lpSum(x[a] for a in A if a[0] == v) == (1 if v else K)
        m += pulp.lpSum(x[a] for a in A if a[1] == v) == (1 if v else K)
    if kind == "load":                     # u[i] = load after customer i
        u = {i: pulp.LpVariable(f"u{i}", q[i], Q) for i in V}
        for i, j in A:
            if i and j and q[i] + q[j] <= Q:
                m += u[i] - u[j] + Q * x[i, j] <= Q - q[j]
            elif i and j:
                m += x[i, j] == 0
    if kind == "flow":                     # f[i,j] = load carried on arc
        f = pulp.LpVariable.dicts("f", A, 0)
        for j in V:
            m += pulp.lpSum(f[a] for a in A if a[1] == j) \
                - pulp.lpSum(f[a] for a in A if a[0] == j) == q[j]
        for i, j in A:
            m += f[i, j] >= q[j] * x[i, j]
            m += f[i, j] <= (Q - q[i]) * x[i, j]
    if kind == "capacity cuts":
        for k in range(2, n):
            for S in map(set, combinations(V, k)):
                r = math.ceil(sum(q[v] for v in S) / Q)
                m += pulp.lpSum(x[i, j] for i, j in A
                                if i in S and j not in S) >= r
    m.solve(pulp.PULP_CBC_CMD(msg=0))
    return pulp.value(m.objective)
# [partition]
def partition(n, d, q, Q, K, integer=False):
    """set partitioning over the best tour of every feasible set"""
    best = {(frozenset([j]), j): d(0, j) for j in range(1, n)}
    level = list(best)
    while level:                           # Held-Karp limited by capacity
        new = {}
        for S, i in level:
            for j in set(range(1, n)) - S:
                if sum(q[v] for v in S) + q[j] <= Q:
                    key, c = (S | {j}, j), best[S, i] + d(i, j)
                    new[key] = min(c, new.get(key, c))
        best.update(new)
        level = list(new)
    cost = {}
    for (S, i), c in best.items():
        cost[S] = min(c + d(i, 0), cost.get(S, float("inf")))
    m = pulp.LpProblem("sp", pulp.LpMinimize)
    y = {S: pulp.LpVariable(f"y{k}", 0, None,
                            "Binary" if integer else "Continuous")
         for k, S in enumerate(cost)}
    m += pulp.lpSum(cost[S] * y[S] for S in cost)
    m += pulp.lpSum(y.values()) == K
    for v in range(1, n):
        m += pulp.lpSum(y[S] for S in cost if v in S) == 1
    m.solve(pulp.PULP_CBC_CMD(msg=0))
    return pulp.value(m.objective), len(cost)
# [run]
if __name__ == "__main__":
    import random
    from sepidar import dist, DEMAND, CAPACITY
    cases = [("Sepidar", 9, dist, DEMAND, CAPACITY)]
    for seed in (4, 8):
        r = random.Random(seed)
        P = [(r.randint(0, 50), r.randint(0, 50)) for _ in range(12)]
        q = [0] + [r.randint(3, 12) for _ in range(11)]
        cases.append((f"random {seed}", 12, lambda i, j, P=P: abs(
            P[i][0] - P[j][0]) + abs(P[i][1] - P[j][1]), q, 25))
    for name, n, d, q, Q in cases:
        K = math.ceil(sum(q) / Q)
        print(f"{name}  K={K}")
        for kind in ("assignment", "load", "flow", "capacity cuts"):
            print(f"   {kind:15s}{bound(n, d, q, Q, K, kind):8.2f}")
        z, sets = partition(n, d, q, Q, K)
        print(f"   {'partition':15s}{z:8.2f}   {sets} sets")
        print(f"   {'optimal':15s}{partition(n, d, q, Q, K, True)[0]:8.2f}")
