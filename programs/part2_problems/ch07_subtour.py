# [main]
import pulp
from itertools import combinations

def components(n, edges):
    adj = {v: [] for v in range(n)}
    for i, j in edges:
        adj[i].append(j)
        adj[j].append(i)
    left, parts = set(range(n)), []
    while left:
        stack, part = [min(left)], set()
        while stack:
            v = stack.pop()
            if v not in part:
                part.add(v)
                stack += adj[v]
        parts.append(part)
        left -= part
    return parts

def tsp(n, d, show=True):
    """degree model + subtour cuts added only when they are violated"""
    E = list(combinations(range(n), 2))
    m = pulp.LpProblem("tsp", pulp.LpMinimize)
    x = pulp.LpVariable.dicts("x", E, cat="Binary")
    m += pulp.lpSum(d(i, j) * x[i, j] for i, j in E)
    for v in range(n):
        m += pulp.lpSum(x[e] for e in E if v in e) == 2
    rounds = 0
    while True:
        m.solve(pulp.PULP_CBC_CMD(msg=0))
        rounds += 1
        used = [e for e in E if x[e].value() > 0.5]
        parts = components(n, used)
        if show:
            print("round", rounds, "value", pulp.value(m.objective), parts)
        if len(parts) == 1:
            return pulp.value(m.objective), used, rounds
        # S and its complement give the same cut: with two parts add one
        for S in parts if len(parts) > 2 else parts[:1]:
            m += pulp.lpSum(x[i, j] for i, j in E
                            if (i in S) != (j in S)) >= 2
# [holes]
HOLES = [(1, 2), (2, 2), (1, 1), (7, 3), (6, 3), (9, 1)]
metric = lambda P: lambda i, j: (abs(P[i][0] - P[j][0])
                                 + abs(P[i][1] - P[j][1]))
if __name__ == "__main__":
    tsp(6, metric(HOLES))
    from sepidar import dist
    tsp(9, dist)
    import random
    from time import perf_counter
    rng = random.Random(3)
    for n in (20, 40, 60):
        P = [(rng.randint(0, 99), rng.randint(0, 99)) for _ in range(n)]
        t = perf_counter()
        value, _, rounds = tsp(n, metric(P), show=False)
        print(n, "cities  value", value, " rounds", rounds,
              f" {perf_counter() - t:.1f} s")
