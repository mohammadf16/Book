"""Branch and cut for the CVRP: two-index model, capacity cuts, HiGHS LP."""
import heapq
import math
import random
import sys
import time
import highspy
import numpy as np

INF = highspy.kHighsInf

class Relaxation:
    """linear program over the edges; cuts are added as rows"""
    def __init__(self, D, q, Q, K):
        n = len(q)
        self.n, self.q, self.Q = n, q, Q
        self.edges = [(i, j) for i in range(n) for j in range(i + 1, n)]
        self.h = highspy.Highs()
        self.h.silent()
        for i, j in self.edges:
            self.h.addCol(float(D[i][j]), 0, 1 if i else 2, 0, [], [])
        for v in range(n):
            rows = [k for k, e in enumerate(self.edges) if v in e]
            two = 2 * K if v == 0 else 2
            self.h.addRow(two, two, len(rows), rows, [1.0] * len(rows))
        self.known = set()

    def solve(self, fixed):
        for k, (lo, hi) in fixed.items():
            self.h.changeColBounds(k, lo, hi)
        self.h.run()
        ok = self.h.getModelStatus() == highspy.HighsModelStatus.kOptimal
        x = np.array(self.h.getSolution().col_value) if ok else None
        value = self.h.getInfo().objective_function_value if ok else INF
        for k in fixed:                        # back to the root bounds
            self.h.changeColBounds(k, 0, 1 if self.edges[k][0] else 2)
        return value, x

    def add(self, S):
        k = math.ceil(sum(self.q[v] for v in S) / self.Q - 1e-9)
        cols = [c for c, (i, j) in enumerate(self.edges)
                if (i in S) != (j in S)]
        self.h.addRow(2 * k, INF, len(cols), cols, [1.0] * len(cols))
        self.known.add(frozenset(S))

# [cuts]
def violated(lp, x, rng, tries=3):
    """groups whose border flow is below twice their vehicle number"""
    n, flow = lp.n, np.zeros((lp.n, lp.n))
    for (i, j), v in zip(lp.edges, x):
        flow[i, j] = flow[j, i] = v
    found = {}
    for start in list(range(1, n)) * tries:
        S, load, border = {start}, lp.q[start], 2.0
        while True:
            k = math.ceil(load / lp.Q - 1e-9)
            if border < 2 * k - 1e-4 and frozenset(S) not in lp.known:
                found[frozenset(S)] = 2 * k - border
            near = {j: flow[j, list(S)].sum() for j in range(1, n)
                    if j not in S}
            near = {j: v + 1e-3 * rng.random()
                    for j, v in near.items() if v > 1e-6}
            if not near:
                break
            j = max(near, key=near.get)
            border += 2 - 2 * flow[j, list(S)].sum()
            S.add(j)
            load += lp.q[j]
    return sorted(found, key=found.get, reverse=True)[:15]
# [/cuts]

# [tree]
def branch_and_cut(D, q, Q, K, upper=INF, seconds=60, log=False):
    lp, rng = Relaxation(D, q, Q, K), random.Random(1)
    nodes, count, best = [(0.0, 0, (0, 0), {})], 0, None
    stop = time.perf_counter() + seconds
    while nodes and time.perf_counter() < stop:
        parent, _, _, fixed = heapq.heappop(nodes)
        if parent > upper - 1 + 1e-6:          # lengths are integers
            nodes = []
            break
        count += 1
        rounds, added = 0, 0
        while True:
            value, x = lp.solve(fixed)
            if x is None or value > upper - 1 + 1e-6:
                break
            cuts = violated(lp, x, rng)
            rounds, added = rounds + 1, added + len(cuts)
            if log is True and count == 1:
                print(f"  root round {rounds:2d}  value {value:8.2f}"
                      f"  new cuts {len(cuts)}")
            if not cuts:
                break
            for S in cuts:
                lp.add(S)
        if x is None or value > upper - 1 + 1e-6:
            state = "closed" if x is not None else "infeasible"
        else:
            part = np.abs(x - np.round(x))
            k = int(part.argmax())
            if part[k] < 1e-6:
                upper, best, state = value, np.round(x), "integer"
            else:
                state = f"edge {lp.edges[k]} = {x[k]:.2f}"
                down, up = math.floor(x[k]), math.ceil(x[k])
                old = fixed.get(k, (0, 1 if lp.edges[k][0] else 2))
                for side in ((old[0], down), (up, old[1])):
                    heapq.heappush(nodes, (value, -count, side,
                                           {**fixed, k: side}))
        if log:
            print(f"node {count:3d}  value {value:8.2f}"
                  f"  cuts {added:3d}  {state}")
    lower = min([upper] + [node[0] for node in nodes])
    return lower, upper, count, len(lp.known), best, lp.edges
# [/tree]

def routes(edges, x):
    adj = {}
    for (i, j), v in zip(edges, x):
        for _ in range(int(v)):
            adj.setdefault(i, []).append(j)
            adj.setdefault(j, []).append(i)
    plan = []
    while adj[0]:
        r, at = [], 0
        while True:
            nxt = adj[at].pop()
            adj[nxt].remove(at)
            if nxt == 0:
                break
            r.append(nxt)
            at = nxt
        plan.append(r)
    return plan

def field(n, Q, seed):
    """n customers on a 100 x 100 square, city-block kilometres"""
    rng = random.Random(seed)
    xy = [(50, 50)] + [(rng.randrange(101), rng.randrange(101))
                       for _ in range(n)]
    q = [0] + [rng.randint(5, 25) for _ in range(n)]
    D = [[abs(a[0] - b[0]) + abs(a[1] - b[1]) for b in xy] for a in xy]
    return D, q, math.ceil(sum(q) / Q)

if __name__ == "__main__":
    from sepidar import DEMAND, CAPACITY, dist
    D = [[dist(i, j) for j in range(9)] for i in range(9)]
    print("Sepidar")
    out = branch_and_cut(D, DEMAND, CAPACITY, 3, log=True)
    print(" ", out[1], routes(out[5], out[4]))
    for n, seed in ((15, 1), (15, 2), (20, 3), (25, 5), (25, 6)):
        D, q, K = field(n, 80, seed)
        t = time.perf_counter()
        low, up, nodes, cuts, x, _ = branch_and_cut(
            D, q, 80, K, log="tree" if seed == 5 else False)
        print(f"n={n} vans {K}: lower {low:6.1f} upper {up:6.1f}"
              f"  nodes {nodes:4d}  cuts {cuts:4d}")
        print(f"{time.perf_counter() - t:6.1f} s", file=sys.stderr)
