"""Enumerate every useful route, solve the pool, write a certificate."""
import json
import os
import sys
import time
from itertools import combinations
import highspy
import numpy as np
import scipy.sparse as sp
from numba import njit
from ch16_qroute import BEST
from ch18_label import neighbours
from ch20_cuts import start, tighten
from race import check, instance, length, Q

CAP = 20_000_000

# [home]
def short_lists(D, k=8):
    """near[j]: the k nearest customers of j. A subset of near[j] is a
    number with k bits. bit[i, j]: the bit of j in near[i], or 0;
    move[i, j, A]: what j remembers of i and of the subset A of near[i]"""
    n = len(D)
    near = np.array([[i for i in np.argsort(D[j]) if i not in (0, j)][:k]
                     for j in range(n)])
    bit = np.zeros((n, n), np.int64)
    move = np.zeros((n, n, 1 << k), np.int64)
    A = np.arange(1 << k)
    for i in range(1, n):
        for t, c in enumerate(near[i]):
            bit[i, c] = 1 << t
    for i in range(1, n):
        for j in range(1, n):
            move[i, j] = bit[j, i]
            for t, c in enumerate(near[i]):
                move[i, j] |= (A >> t & 1) * bit[j, c]
    return near, bit, move

@njit
def way_home(C, q, u, bit, move):
    """home[l, i, A]: least reduced cost from i (included) to the depot
    with at most l units when the subset A of near[i] is forbidden"""
    n, size = len(q), move.shape[2]
    home = np.full((Q + 1, n, size), 1e9)
    for l in range(1, Q + 1):
        for i in range(1, n):
            left = l - q[i]
            if left < 0:
                continue
            for A in range(size):
                best = C[i, 0]
                for j in range(1, n):
                    if j != i and q[j] <= left and not A & bit[i, j]:
                        v = C[i, j] + home[left, j, move[i, j, A]]
                        best = min(best, v)
                home[l, i, A] = best - u[i]
    return home

# [enumerate]
@njit
def enumerate_routes(C, D, q, u, home, member, penalty, near, gap):
    """every elementary route with reduced cost below the gap; of two
    partial routes with equal set and equal end the shorter one stays"""
    n, size = len(q), 0
    cost, km = np.empty(CAP), np.empty(CAP)
    seen, odd = np.empty(CAP, np.int64), np.empty(CAP, np.int64)
    node, parent = np.empty(CAP, np.int8), np.empty(CAP, np.int32)
    link, keep = np.empty(CAP, np.int32), np.zeros(CAP, np.bool_)
    first = np.full((Q + 1, n), -1)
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
            if load > 0:                       # by set, the shortest first
                todo = todo[np.argsort(km[todo])]
                todo = todo[np.argsort(seen[todo], kind="mergesort")]
            before = -1
            for x in todo:
                c, d, S, state = -u[0], 0.0, 0, 0
                if x >= 0:
                    c, d, S, state = cost[x], km[x], seen[x], odd[x]
                    if S == before:
                        continue
                    before = S
                    keep[x] = True
                for j in range(1, n):
                    if (S >> j) & 1 or load + q[j] > Q:
                        continue
                    A = 0                      # visited friends of j
                    for t in range(near.shape[1]):
                        A |= (S >> near[j, t] & 1) << t
                    new = c + C[i, j] - u[j]
                    hit, s = state & member[j], 0
                    while hit:
                        if hit & 1:
                            new += penalty[s]
                        hit, s = hit >> 1, s + 1
                    if new + home[Q - load, j, A] + u[j] >= gap:
                        continue
                    if size == CAP:
                        return cost, km, seen, node, parent, keep, -1
                    cost[size], km[size] = new, d + D[i, j]
                    node[size], parent[size] = j, x
                    seen[size], odd[size] = S | (1 << j), state ^ member[j]
                    link[size] = first[load + q[j], j]
                    first[load + q[j], j] = size
                    size += 1
    return cost, km, seen, node, parent, keep, size

def pool(C, D, q, u, triples, gap):
    """the shortest route of every set that survives"""
    near, bit, move = short_lists(D)
    home = way_home(C, q, u, bit, move)
    member = np.zeros(len(q), np.int64)
    for s, (T, _) in enumerate(triples):
        for j in T:
            member[j] |= 1 << s
    penalty = np.array([p for _, p in triples] + [0.0])
    cost, km, seen, node, parent, keep, size = enumerate_routes(
        C, D, q, u, home, member, penalty, near, gap)
    assert size >= 0, "too many labels: the gap is too large"
    best = {}
    for x in np.flatnonzero(keep[:size]):
        if cost[x] + C[node[x], 0] < gap:
            total, S = km[x] + D[node[x], 0], int(seen[x])
            if S not in best or total < best[S][0]:
                best[S] = total, x
    routes = []
    for total, x in best.values():
        route = []
        while x >= 0:
            route.append(int(node[x]))
            x = parent[x]
        routes.append((float(total), route))
    return routes, size

# [mip]
def solve(routes, n, extra, integer, seconds=300):
    """serve every customer once; extra rows: (weights, low, high)"""
    inside = np.zeros((n - 1, len(routes)))
    for k, (_, route) in enumerate(routes):
        inside[np.array(route) - 1, k] = 1
    A = sp.csc_matrix(np.vstack([inside] + [w for w, _, _ in extra]))
    lp = highspy.HighsLp()
    lp.num_col_, lp.num_row_ = len(routes), A.shape[0]
    lp.col_cost_ = np.array([c for c, _ in routes])
    lp.col_lower_ = np.zeros(len(routes))
    lp.col_upper_ = np.ones(len(routes)) * (1 if integer else 1e9)
    lp.row_lower_ = np.r_[np.ones(n - 1), [low for _, low, _ in extra]]
    lp.row_upper_ = np.r_[np.ones(n - 1), [high for _, _, high in extra]]
    lp.a_matrix_.format_ = highspy.MatrixFormat.kColwise
    lp.a_matrix_.start_, lp.a_matrix_.index_ = A.indptr, A.indices
    lp.a_matrix_.value_ = A.data
    if integer:
        lp.integrality_ = [highspy.HighsVarType.kInteger] * len(routes)
    h = highspy.Highs()
    h.silent()
    h.setOptionValue("mip_rel_gap", 0.0)
    h.setOptionValue("time_limit", float(seconds))
    h.passModel(lp)
    h.run()
    x = np.array(h.getSolution().col_value)
    done = h.getModelStatus() == highspy.HighsModelStatus.kOptimal
    return (done, h.getInfo().objective_function_value, x,
            np.array(h.getSolution().col_dual))

# [shrink]
def shrink(routes, q, sets, upper, rounds=25):
    """cuts are free in the pool: every round adds violated ones and
    removes the routes whose reduced cost reaches the gap"""
    n, chosen = len(q), []
    T = np.array(list(combinations(range(1, n), 3)))
    for _ in range(rounds):
        has = np.zeros((n, len(routes)))
        for k, (_, route) in enumerate(routes):
            has[route, k] = 1
        group = lambda S: has[list(S)].sum(axis=0)
        rows = [(group(S) // 2, -np.inf, 1.0) if kind == "row"
                else (np.minimum(group(S), 1), k, np.inf)
                for kind, S, k in chosen]
        done, value, x, rc = solve(routes, n, rows, False)
        stay = rc < upper - value
        used = x > 1e-9
        both = sum(has[:, used][T[:, t]] for t in range(3)) >= 2
        left = both @ x[used]
        new = [("row", tuple(T[t]), 1) for t in np.argsort(-left)[:40]
               if left[t] > 1.02]
        new += [("cap", S, k) for S, k in sets
                if np.minimum(group(S), 1) @ x < k - 0.02
                and ("cap", S, k) not in chosen]
        routes = [r for r, ok in zip(routes, stay) if ok]
        if not new:
            break
        chosen += new
    return routes, value

# [main]
if __name__ == "__main__":
    chosen = [int(a) for a in sys.argv[1:]] or range(1, 11)
    os.makedirs("proofs", exist_ok=True)
    print(" n    upper    bound    gap   labels  routes  left   pool lp"
          "   optimum  time")
    for s in chosen:
        _, q, D = instance(s)
        q, D = np.array(q), np.array(D)
        upper, t0 = BEST[s - 1] + 0.06, time.time()
        m = start(D, q, near := neighbours(D, 8))
        z, u, C, triples, _ = tighten(m, near, upper - 0.5)
        routes, size = pool(C, D, q, u, triples, upper - z)
        sets = [(S, -(-q[list(S)].sum() // Q))
                for kind, S, _ in m.cuts if kind == "cap"]
        few, lp = shrink(routes, q, sets, upper)
        done, _, x, _ = solve(few, len(q), [], True)
        assert done
        plan = [r for v, (_, r) in zip(x, few) if v > 0.5]
        check(q, plan)
        print(f"{s:2d} {upper:8.2f} {z:8.2f} {upper - z:6.2f} {size:8d}"
              f" {len(routes):7d} {len(few):5d} {lp:9.2f}"
              f" {length(D, plan):9.3f} {time.time() - t0:5.1f}", flush=True)
        cuts = [(kind, sorted(map(int, S)), int(k), float(v))
                for kind, S, k, v in m.active]
        with open(f"proofs/{s}.json", "w") as f:
            json.dump(dict(seed=s, plan=plan, cuts=cuts,
                           prices=[float(v) for v in u]), f)
