"""Independent check of the proofs: plain Python, another MIP solver and
no code shared with the solver (only the instance generator)."""
import json
import sys
import time
from functools import lru_cache
import pulp
from race import instance, Q

# [prices]
def prepare(q, D, u, cuts):
    """check the cuts; value of the prices, arc costs and triples"""
    n, K = len(q), -(-sum(q) // Q)
    assert min(u) >= -1e-9
    z, C = sum(u[1:]) + K * u[0], [row[:] for row in D]
    triples = []
    for kind, S, k, v in cuts:
        S = set(S)
        assert v >= 0 and 0 not in S
        if kind == "cap":
            assert k == -(-sum(q[i] for i in S) // Q)
            z += 2 * k * v
            for i in range(n):
                for j in range(n):
                    if (i in S) != (j in S):
                        C[i][j] -= v
        else:
            assert len(S) == 3 and k == 1
            z -= v
            triples.append((S, v))
    return z, C, triples

# [check]
TINY, MARGIN = 1e-7, 1e-5          # MARGIN covers 60 routes at -TINY each

def examine(proof):
    _, q, D = instance(proof["seed"])
    n, plan = len(q), proof["plan"]
    # 1. the plan
    assert sorted(i for r in plan for i in r) == list(range(1, n))
    assert all(sum(q[i] for i in r) <= Q for r in plan)
    km = sum(D[a][b] for r in plan for a, b in zip([0] + r, r + [0]))
    # 2. and 3. the cuts and the bound
    u = proof["prices"]
    z, C, triples = prepare(q, D, u, proof["cuts"])
    everyone = range(1, n)
    # never below zero: a false bound z > km must not hide its own proof
    limit = max(km - z, 0.0) + MARGIN
    friends = [frozenset(sorted(everyone, key=lambda i: D[i][j])[:9])
               for j in range(n)]              # j itself is the nearest

    @lru_cache(maxsize=None)
    def home(load, i, tabu):
        """cheapest way from i to the depot; i may forget old visits"""
        left, tabu = load - q[i], tabu | {i}
        return min([C[i][0]] + [
            C[i][j] + home(left, j, tabu & friends[j])
            for j in everyone if q[j] <= left and j not in tabu]) - u[i]

    # 4. every route that a better plan could use
    routes, lowest = {}, 1e9
    layer = {(frozenset(), 0): (-u[0], 0.0)}   # set, end -> reduced, km
    while layer:
        later = {}
        for (S, i), (c, d) in layer.items():
            left = Q - sum(q[k] for k in S)
            if i:
                lowest = min(lowest, c + C[i][0])
                assert lowest > -TINY, f"false bound: {lowest:.3g}"
                if c + C[i][0] < limit:
                    routes[S] = min(routes.get(S, 1e9), d + D[i][0])
            for j in everyone:
                if q[j] > left or j in S:
                    continue
                new = c + C[i][j]
                if new + home(left, j, S & friends[j]) >= limit:
                    continue
                new += sum(v for T, v in triples
                           if j in T and len(S & T) == 1) - u[j]
                key, way = (S | {j}, j), d + D[i][j]
                if key not in later or way < later[key][1]:
                    later[key] = new, way
        layer = later
    # 5. no better plan among them
    model = pulp.LpProblem("pool")
    sets = list(routes)
    x = pulp.LpVariable.dicts("x", range(len(sets)), cat="Binary")
    model += pulp.lpSum(routes[S] * x[k] for k, S in enumerate(sets))
    for i in range(1, n):
        model += pulp.lpSum(x[k] for k, S in enumerate(sets) if i in S) == 1
    for kind, S, k, _ in proof["cuts"]:        # valid, and a great help
        part = [t for t, R in enumerate(sets)
                if len(R & set(S)) >= (1 if kind == "cap" else 2)]
        total = pulp.lpSum(x[t] for t in part)
        model += total >= k if kind == "cap" else total <= 1
    status = model.solve(pulp.PULP_CBC_CMD(msg=0, timeLimit=600))
    name = pulp.LpStatus[status]
    best = pulp.value(model.objective) if name == "Optimal" else None
    return km, z, lowest, len(routes), name, best

# [main]
if __name__ == "__main__":
    chosen = [int(a) for a in sys.argv[1:]] or range(1, 11)
    print(" n       plan     bound  lowest  routes  better plan?  seconds")
    for seed in chosen:
        with open(f"proofs/{seed}.json") as f:
            proof = json.load(f)
        t = time.time()
        km, z, low, count, name, best = examine(proof)
        assert name in ("Optimal", "Infeasible"), "not finished"
        verdict = ("none" if best is None or best > km - 1e-6
                   else f"{best:.3f}")
        print(f"{seed:2d} {km:10.4f} {z:9.3f} {low:7.1e}"
              f" {count:7d}  {verdict:>12s} {time.time() - t:8.1f}",
              flush=True)
