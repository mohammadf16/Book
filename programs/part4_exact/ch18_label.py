"""Label setting with ng-memory and completion bounds (race instances)."""
import time
import numpy as np
from numba import njit
from ch16_qroute import BEST, qroutes
from ch17_race import Master, generate, length
from race import instance, Q

CAP = 4_000_000                                # room for labels

# [label]
@njit
def label(C, q, u, near, rest, prune):
    """all useful partial routes, load by load.
    C arc costs, u prices (u[0]: vehicle), near[j] memory of j as bits,
    rest[l, j] = cheapest walk through j with at most l units (incl. j)"""
    n = len(q)
    cost, seen = np.empty(CAP), np.empty(CAP, np.int64)
    node, parent = np.empty(CAP, np.int64), np.empty(CAP, np.int64)
    link = np.empty(CAP, np.int64)             # chains of equal load, node
    first = np.full((Q + 1, n), -1)
    kept = [[0][:0] for _ in range(n)]         # final labels of each node
    size = 0
    for load in range(Q):
        for i in range(n):
            if load == 0:
                if i > 0:
                    break
                todo = np.array([-1])          # the empty route
            else:
                chain, x = [0][:0], first[load, i]
                while x >= 0:
                    chain.append(x)
                    x = link[x]
                if len(chain) == 0:
                    continue
                todo = np.array(chain)
                todo = todo[np.argsort(cost[todo])]
            for x in todo:
                c, memory = (cost[x], seen[x]) if x >= 0 else (-u[0], 0)
                if x >= 0:
                    beaten = False             # same node, not more load
                    for y in kept[i]:
                        if (cost[y] <= c + 1e-9
                                and seen[y] & memory == seen[y]):
                            beaten = True
                            break
                    if beaten:
                        continue
                    kept[i].append(x)
                for j in range(1, n):
                    if (memory >> j) & 1 or load + q[j] > Q:
                        continue
                    new = c + C[i, j] - u[j]
                    if prune and new + rest[Q - load, j] + u[j] >= -1e-6:
                        continue               # no way to finish below zero
                    cost[size], node[size], parent[size] = new, j, x
                    seen[size] = (memory & near[j]) | (1 << j)
                    link[size] = first[load + q[j], j]
                    first[load + q[j], j] = size
                    size += 1
                    if size == CAP:
                        return cost, node, parent, kept, size
    # full vehicles: no extension, only a dominance check is saved
    for i in range(1, n):
        x = first[Q, i]
        while x >= 0:
            kept[i].append(x)
            x = link[x]
    return cost, node, parent, kept, size

# [price]
def neighbours(D, k):
    """near[j]: j and its k nearest customers, as a bit pattern"""
    near = [0]
    for j in range(1, len(D)):
        close = 1 + np.argsort(D[j, 1:])[:k + 1]
        near.append(sum(1 << int(i) for i in close))
    return np.array(near, np.int64)

def allowed(route, near):
    """is the route possible with this memory?"""
    memory = 0
    for j in route:
        if memory >> j & 1:
            return False
        memory = memory & int(near[j]) | 1 << j
    return True

def price(C, q, u, near, prune=True):
    """routes with negative reduced cost, the best three for every end"""
    walk = qroutes(C, q, u, True)[0][0]
    rest = np.minimum.accumulate(walk, axis=0)
    cost, node, parent, kept, size = label(C, q, u, near, rest, prune)
    assert size < CAP, "too many labels: use a smaller memory"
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

def solve(D, q, near, start, prune=True):
    master, rounds, most = Master(len(q), -(-q.sum() // Q)), 0, 0
    for route in [[i] for i in range(1, len(q))] + start:
        if allowed(route, near):
            master.add(length(D, route), route)
    while True:
        value, u = master.solve()
        found, size = price(D, q, u, near, prune)
        rounds, most = rounds + 1, max(most, size)
        if not found:
            return value, u, master, rounds, most
        for route in found:
            master.add(length(D, route), route)

# [main]
if __name__ == "__main__":
    print("memory  mean gap  rounds  labels(max)  seconds")
    for k in (0, 4, 8, 12, 16):
        rows = []
        for s in range(1, 11):
            _, q, D = instance(s)
            q, D = np.array(q), np.array(D)
            start = generate(D, q, [[i] for i in range(1, 61)])[2].routes
            t = time.time()
            value, _, _, rounds, most = solve(D, q, neighbours(D, k), start)
            rows.append((100 * (1 - value / BEST[s - 1]), rounds, most,
                         time.time() - t))
        gap, rounds, _, sec = np.mean(rows, axis=0)
        most = max(r[2] for r in rows)
        print(f"{k:6d} {gap:8.2f}% {rounds:7.1f} {most:12d} {sec:8.1f}")
