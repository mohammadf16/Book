# [main]
import math
import pulp
from itertools import combinations
from ch07_subtour import components

def cvrp(n, d, q, Q, K, show=True):
    """node 0 = depot; two-index model, rounded capacity cuts on demand"""
    E = list(combinations(range(n), 2))
    m = pulp.LpProblem("cvrp", pulp.LpMinimize)
    x = {(i, j): pulp.LpVariable(f"x_{i}_{j}", 0, 1 if i else 2, "Integer")
         for i, j in E}
    m += pulp.lpSum(d(i, j) * x[i, j] for i, j in E)
    m += pulp.lpSum(x[0, j] for j in range(1, n)) == 2 * K
    for v in range(1, n):
        m += pulp.lpSum(x[e] for e in E if v in e) == 2
    cuts = 0
    while True:
        m.solve(pulp.PULP_CBC_CMD(msg=0))
        used = [e for e in E if e[0] and x[e].value() > 0.5]
        new = 0
        for S in components(n, used):      # customers linked without depot
            load = sum(q[v] for v in S)
            inside = sum(1 for e in used if e[0] in S)
            closed = len(S) > 1 and inside == len(S)       # no depot link
            if 0 not in S and (load > Q or closed):
                m += pulp.lpSum(x[i, j] for i, j in E
                                if (i in S) != (j in S)
                                ) >= 2 * math.ceil(load / Q)
                new += 1
        if show:
            print("value", pulp.value(m.objective), "new cuts", new)
        cuts += new
        if not new:
            routes = [sorted(S) for S in components(n, used) if 0 not in S]
            return pulp.value(m.objective), routes, cuts

if __name__ == "__main__":
    from sepidar import dist, DEMAND, CAPACITY
    for K in (3, 4, 5):
        print("K =", K, cvrp(9, dist, DEMAND, CAPACITY, K, K == 3))
