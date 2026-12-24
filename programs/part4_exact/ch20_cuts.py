"""Cuts inside column generation: rounded capacity and subset-row cuts."""
import time
from itertools import combinations
import highspy
import numpy as np
from numba import njit
from ch16_qroute import BEST, qroutes
from ch17_race import Master, generate, length
from ch18_label import CAP, allowed, neighbours
from ch19_arcs import through
from race import instance, Q

# [master]
class CutMaster(Master):
    """a covering row for every customer, then one row for every cut.
    ("cap", S, k): the routes cross the border of S at least 2k times
    ("row", S, 1): at most one route serves two or three of the triple S"""
    def __init__(self, D, q):
        super().__init__(len(q), -(-q.sum() // Q))
        self.D, self.q, self.n, self.cuts = D, q, len(q), []

    @staticmethod
    def weight(cut, route):
        kind, S, _ = cut
        inside = [i in S for i in [0] + route + [0]]
        if kind == "row":
            return sum(inside) // 2
        return sum(a != b for a, b in zip(inside, inside[1:]))

    def add(self, cost, route):
        nodes, count = np.unique([0] + route, return_counts=True)
        w = np.array([self.weight(c, route) for c in self.cuts])
        rows = np.flatnonzero(w)
        self.lp.addCol(cost, 0.0, highspy.kHighsInf,
                       len(nodes) + len(rows),
                       np.r_[nodes, self.n + rows].astype(np.int32),
                       np.r_[count, w[rows]].astype(float))
        self.routes.append(route)

    def cut(self, kind, S, k):
        new = (kind, frozenset(S), k)
        w = np.array([self.weight(new, r) for r in self.routes])
        cols = np.flatnonzero(w).astype(np.int32)
        low, high = ((2.0 * k, highspy.kHighsInf) if kind == "cap"
                     else (-highspy.kHighsInf, 1.0))
        self.lp.addRow(low, high, len(cols), cols, w[cols].astype(float))
        self.cuts.append(new)

    def drop(self):
        """forget the triple cuts whose price is zero"""
        y = np.array(self.lp.getSolution().row_dual)[self.n:]
        old = [t for t, c in enumerate(self.cuts)
               if c[0] == "row" and y[t] > -1e-7]
        self.lp.deleteRows(len(old),
                           np.array([self.n + t for t in old], np.int32))
        self.cuts = [c for t, c in enumerate(self.cuts)
                     if t not in set(old)]

    def prices(self):
        """value, customer prices, arc costs and (triple, penalty) pairs"""
        value, y = self.solve()
        C, triples = self.D.copy(), []
        self.active = [(*c, abs(v)) for c, v in zip(self.cuts, y[self.n:])
                       if abs(v) > 1e-7]       # kept for the certificate
        for (kind, S, _), v in zip(self.cuts, y[self.n:]):
            if kind == "row" and v < -1e-7:
                triples.append((S, -v))
            elif kind == "cap" and v > 1e-7:   # a discount at the border
                side = np.isin(np.arange(self.n), list(S))
                C -= v * (side[:, None] != side[None, :])
        return value, y[:self.n], C, triples

# [separate]
def capacity_cuts(m, x, most=25):
    """grow a set from every customer, always by the strongest link"""
    flow = np.zeros((m.n, m.n))
    for route, v in zip(m.routes, x):
        if v > 1e-9:
            for a, b in zip([0] + route, route + [0]):
                flow[a, b] += v
                flow[b, a] += v
    found = {}
    rng = np.random.default_rng(len(m.cuts))
    for seed in range(1, m.n):
        for noise in (0, 0.2, 0.4, 0.6):
            S, link = [seed], flow[seed].copy()
            load, border = m.q[seed], flow[seed].sum()
            while len(S) < m.n - 1:
                k = -(-load // Q)
                if border < 2 * k - 0.03:
                    found[frozenset(S)] = 2 * k - border, k
                score = link * (1 + noise * rng.random(m.n))
                score[[0] + S] = -1
                j = score.argmax()
                border += flow[j].sum() - 2 * link[j]
                S.append(int(j))
                load, link = load + m.q[j], link + flow[j]
    old = {S for _, S, _ in m.cuts}
    order = sorted(found, key=lambda S: -found[S][0])
    return [("cap", S, found[S][1]) for S in order if S not in old][:most]

def row_cuts(m, x, most=15):
    """try every triple of customers"""
    used = [(r, v) for r, v in zip(m.routes, x) if v > 1e-9]
    count = np.array([[r.count(i) for i in range(m.n)] for r, _ in used])
    v = np.array([v for _, v in used])
    T = np.array(list(combinations(range(1, m.n), 3)))
    both = count[:, T[:, 0]] + count[:, T[:, 1]] + count[:, T[:, 2]]
    left = v @ (both // 2)
    order = np.argsort(-left)[:most]
    return [("row", frozenset(map(int, T[t])), 1)
            for t in order if left[t] > 1.05]

# [label]
@njit
def label(C, q, u, near, rest, member, penalty):
    """like chapter 18, plus one bit for every triple: is an odd number
    of its customers on board? member[j] = triples of j, as bits"""
    n, size = len(q), 0
    cost, seen = np.empty(CAP), np.empty(CAP, np.int64)
    odd, link = np.empty(CAP, np.int64), np.empty(CAP, np.int64)
    node, parent = np.empty(CAP, np.int64), np.empty(CAP, np.int64)
    first = np.full((Q + 1, n), -1)
    kept = [[0][:0] for _ in range(n)]
    for load in range(Q + 1):
        for i in range(n):
            if (load == 0) != (i == 0):
                continue
            chain, x = [0][:0], first[load, i]
            while x >= 0:
                chain.append(x)
                x = link[x]
            if load == 0:
                chain.append(-1)
            if len(chain) == 0:
                continue
            todo = np.array(chain)
            if load > 0:
                todo = todo[np.argsort(cost[todo])]
            for x in todo:
                c, memory, state = -u[0], 0, 0
                if x >= 0:
                    c, memory, state = cost[x], seen[x], odd[x]
                    beaten = False
                    for y in kept[i]:
                        if cost[y] > c + 1e-9:
                            continue
                        if seen[y] & memory != seen[y]:
                            continue
                        risk, s = odd[y] & ~state, 0
                        extra = 0.0            # penalties only y may meet
                        while risk:
                            if risk & 1:
                                extra += penalty[s]
                            risk, s = risk >> 1, s + 1
                        if cost[y] + extra <= c + 1e-9:
                            beaten = True
                            break
                    if beaten:
                        continue
                    kept[i].append(x)
                for j in range(1, n):
                    if (memory >> j) & 1 or load + q[j] > Q:
                        continue
                    new = c + C[i, j] - u[j]
                    hit, s = state & member[j], 0
                    while hit:                 # the triple is complete
                        if hit & 1:
                            new += penalty[s]
                        hit, s = hit >> 1, s + 1
                    if new + rest[Q - load, j] + u[j] >= -1e-6:
                        continue
                    cost[size], node[size], parent[size] = new, j, x
                    seen[size] = (memory & near[j]) | (1 << j)
                    odd[size] = state ^ member[j]
                    link[size] = first[load + q[j], j]
                    first[load + q[j], j] = size
                    size += 1
                    if size == CAP:
                        return cost, node, parent, kept, size
    return cost, node, parent, kept, size

# [loop]
def price(C, q, u, near, triples):
    walk = qroutes(C, q, u, True)[0][0]
    rest = np.minimum.accumulate(walk, axis=0)
    assert len(triples) < 63
    member = np.zeros(len(q), np.int64)
    for s, (S, _) in enumerate(triples):
        for j in S:
            member[j] |= 1 << s
    penalty = np.array([p for _, p in triples] + [0.0])
    cost, node, parent, kept, size = label(C, q, u, near, rest,
                                           member, penalty)
    assert size < CAP, "too many labels"
    found = []
    for i in range(1, len(q)):
        for x in sorted(kept[i], key=lambda x: cost[x])[:3]:
            if cost[x] + C[i, 0] < -1e-6:
                route = []
                while x >= 0:
                    route.append(int(node[x]))
                    x = parent[x]
                found.append(route[::-1])
    return found, size

def converge(m, near):
    """column generation with the present cuts"""
    while True:
        value, u, C, triples = m.prices()
        found, size = price(C, m.q, u, near, triples)
        if not found:
            return value, u, C, triples, size
        for route in found:
            m.add(length(m.D, route), route)

def start(D, q, near):
    m = CutMaster(D, q)
    singles = [[i] for i in range(1, len(q))]
    for route in generate(D, q, singles)[2].routes:
        if allowed(route, near):
            m.add(length(D, route), route)
    return m

def tighten(m, near, target, triples=True, most=62):
    """capacity cuts until none is left, then triples as well;
    stop when the bound reaches the target"""
    result = converge(m, near)
    phase = 1
    while result[0] < target:
        x = np.array(m.lp.getSolution().col_value)
        new = capacity_cuts(m, x)
        if triples and (phase == 2 or not new):
            phase = 2
            m.drop()
            room = most - sum(c[0] == "row" for c in m.cuts)
            new += row_cuts(m, x, min(15, room)) if room else []
        if not new:
            break
        for c in new:
            m.cut(*c)
        before, result = result[0], converge(m, near)
        if phase == 2 and len(new) < 15 and result[0] - before < 0.01:
            break                              # hardly any progress
    return result

# [main]
if __name__ == "__main__":
    print(" n    ng-8    +cap    +row   cuts  labels    s"
          "   gaps in %      arcs in %")
    rows = []
    for s in range(1, 11):
        _, q, D = instance(s)
        q, D, t = np.array(q), np.array(D), time.time()
        near = neighbours(D, 8)
        m = start(D, q, near)
        best, line, left = BEST[s - 1], [], []
        for step in (0, 1, 2):
            if step == 0:
                z, u, C, *_ = converge(m, near)
            else:
                z, u, C, _, size = tighten(m, near, best - 0.05,
                                           step == 2)
            line.append(z)
            T = through(C, q, u)               # triples only add to this
            left.append(100 * (T < best + 0.05 - z).sum() / (61 * 60))
        t = time.time() - t
        gaps = [100 - 100 * z / best for z in line]
        rows.append(gaps + left + [t])
        kinds = [c[0] for c in m.cuts]
        print(f"{s:2d}" + "".join(f"{z:8.2f}" for z in line),
              f"{kinds.count('cap'):3d}+{kinds.count('row'):2d}"
              f"{size:8d}{t:5.1f} "
              + "".join(f"{abs(g):5.2f}" for g in gaps) + "  "
              + "".join(f"{a:4.0f}" for a in left), flush=True)
    print("mean", " ".join(f"{v:.2f}" for v in np.mean(rows, axis=0)))
