"""Branch, cut and price for the race; every decision is a row."""
import heapq
import sys
import time
import highspy
import numpy as np
from ch16_qroute import BEST
from ch18_label import neighbours
from ch20_cuts import (CutMaster, allowed, capacity_cuts, converge,
                       generate, length, row_cuts)
from race import check, instance, Q

FREE = highspy.kHighsInf
EPS, BIG = 1e-6, 1e5

# [master]
class TreeMaster(CutMaster):
    """decisions ("cap", S, 1) or ("cap", S, 2): the border of S is
    crossed exactly twice, or at least four times"""
    def __init__(self, D, q):
        super().__init__(D, q)
        self.rows = {}                         # S -> row of its decision

    def decide(self, node):
        """switch on the rows of this node, all others off"""
        for S, t in self.rows.items():
            low, high = {None: (0.0, FREE), "one": (0.0, 2.0),
                         "more": (4.0, FREE)}[node.get(S)]
            self.lp.changeRowBounds(self.n + t, low, high)

    def new_row(self, S):
        if S not in self.rows:
            self.rows[S] = len(self.cuts)
            self.cut("cap", S, 0)
            row = np.array([self.n + self.rows[S]], np.int32)
            for size in (4.0, -4.0):           # keeps every node feasible
                self.lp.addCol(BIG, 0.0, FREE, 1, row, np.array([size]))
                self.routes.append([])

    def drop(self):
        """after deleting rows the decisions must find their new places"""
        super().drop()
        place = {}
        for t, (kind, S, k) in enumerate(self.cuts):
            if kind == "cap" and k == 0:
                place[S] = t
        self.rows = place

    def prices(self):
        value, y = self.solve()
        C, triples = self.D.copy(), []
        for (kind, S, _), v in zip(self.cuts, y[self.n:]):
            if abs(v) < 1e-7:
                continue
            if kind == "row":
                triples.append((S, -v))
            else:                              # v < 0 makes a toll
                side = np.isin(np.arange(self.n), list(S))
                C -= v * (side[:, None] != side[None, :])
        return value, y[:self.n], C, triples

# [node]
def border(m, x, S):
    return sum(v * m.weight(("cap", S, 0), r)
               for r, v in zip(m.routes, x) if v > EPS)

def bound(m, near, node, best, triples):
    """column generation and cuts inside one node; when a round of cuts
    closes less than 3 % of the gap, branching is the better investment"""
    m.decide(node)
    last = -1e9
    while True:
        value, *_ = converge(m, near)
        if value > best - EPS:
            return value, None
        x = np.array(m.lp.getSolution().col_value)
        if value - last < 0.03 * (best - value):
            return value, x
        last = value
        new = capacity_cuts(m, x)
        if len(new) < 5 and triples:
            m.drop()
            room = triples - sum(c[0] == "row" for c in m.cuts)
            new += row_cuts(m, x, min(15, room)) if room > 0 else []
        if not new:
            return value, x
        for c in new:
            m.cut(*c)

def candidates(m, x, most=12):
    """pairs and larger groups whose border flow is far from 2 and 4"""
    groups = {}
    for route, v in zip(m.routes, x):
        if v > EPS:
            for a in range(len(route)):
                for b in range(a + 2, min(len(route), a + 6) + 1):
                    groups[frozenset(route[a:b])] = 0.0
    for S in groups:
        groups[S] = border(m, x, S)
    good = [S for S in groups if 2 + 1e-4 < groups[S] < 4 - 1e-4]
    good.sort(key=lambda S: (abs(groups[S] - 3), len(S), sorted(S)))
    return good[:most]

def choose(m, x, node, value):
    """try both children of every candidate without new columns"""
    best = -1.0, None
    for S in candidates(m, x):
        m.new_row(S)
        gain = []
        for side in ("one", "more"):
            m.decide({**node, S: side})
            gain.append(max(m.solve()[0] - value, 0.01))
        best = max(best, (gain[0] * gain[1], S), key=lambda t: t[0])
    return best[1]

# [tree]
def tree(D, q, best, triples, seconds=60, log=False):
    near = neighbours(D, 8)
    m, plan, t = TreeMaster(D, q), None, time.time()
    singles = [[i] for i in range(1, len(q))]
    for route in generate(D, q, singles)[2].routes:
        if allowed(route, near):
            m.add(length(D, route), route)
    heap, count, root = [(0.0, 0, {})], 0, None
    while heap and time.time() - t < seconds:
        low, _, node = heapq.heappop(heap)
        if low > best - EPS:
            break
        value, x = bound(m, near, node, best, triples)
        count += 1
        root = value if root is None else root
        S = None
        if x is not None:
            S = choose(m, x, node, value)
            if S is None:                      # all borders are 2 or 4
                best = value
                plan = [r for r, v in zip(m.routes, x) if v > 0.5]
        if log:
            print(f"node {count:3d} depth {len(node)} parent {low:8.2f}"
                  f" bound {value:8.2f} open {len(heap):3d}"
                  f" best {best:8.2f}", flush=True)
        if S is not None:
            for side in ("one", "more"):
                heapq.heappush(heap, (value, -2 * count - (side == "one"),
                                      {**node, S: side}))
    lower = min([best] + [h[0] for h in heap])
    return best, lower, plan, count, root, time.time() - t

# [main]
if __name__ == "__main__":
    print("        with triple cuts      |  capacity cuts only")
    print(" n  nodes   root   lower    best    s |"
          " nodes   root   lower    best    s")
    for s in range(1, 11):
        _, q, D = instance(s)
        q, D = np.array(q), np.array(D)
        text = f"{s:2d}"
        for triples in (40, 0):
            best, low, plan, nodes, root, t = tree(
                D, q, BEST[s - 1] + 0.06, triples, 240)
            if plan:
                check(q, plan)
            text += (f"{nodes:6d} {root:6.0f} {low:7.2f} {best:7.2f}"
                     f"{'*' if plan else ' '}{t:4.0f} |")
        print(text.rstrip(" |"), flush=True)
