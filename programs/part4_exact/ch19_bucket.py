"""How many dominance tests does a bucket graph save?  VRPTW pricing."""
import random
import numpy as np
from math import hypot
from numba import njit

H, SERVICE, CAP = 1000, 20, 600_000

def instance(n=50, width=250, seed=1):
    r = random.Random(seed)
    xy = [(50, 50)] + [(r.randint(0, 100), r.randint(0, 100))
                       for _ in range(n)]
    D = np.array([[hypot(a - x, b - y) for x, y in xy] for a, b in xy])
    early = np.array([0] + [r.randint(60, H - 160 - width)
                            for _ in range(n)], float)
    late = early + width
    late[0] = H
    q = np.array([0] + [r.randint(5, 25) for _ in range(n)])
    u = np.array([0] + [r.uniform(0.4, 1.15) * 2 * D[0, i] * 0.55
                        for i in range(1, n + 1)])
    return D, early, late, q, u

# [label]
@njit
def label(D, early, late, q, u, near, Q, step):
    """labels in buckets of 'step' minutes; same bucket: treated together.
    returns best reduced cost, labels kept, dominance tests"""
    n = len(q)
    B = int(H / step) + 1
    cost, time = np.empty(CAP), np.empty(CAP)
    load, seen = np.empty(CAP, np.int64), np.empty(CAP, np.int64)
    link = np.empty(CAP, np.int64)
    alive = np.ones(CAP, np.bool_)
    first = np.full((n, B), -1)                  # chain of each bucket
    least = np.full((n, B), np.inf)  # cheapest up to this bucket
    size, tests, best = 1, 0, 0.0
    cost[0], time[0], load[0], seen[0], link[0] = 0, 0, 0, 0, -1
    first[0, 0] = 0
    for b in range(B):
        again = True
        while again:                             # arcs inside one bucket
            again = False
            for i in range(n):
                x = first[i, b]
                while x >= 0:
                    if alive[x]:
                        alive[x] = False         # extended only once
                        for j in range(1, n):
                            if (seen[x] >> j & 1 or j == i
                                    or load[x] + q[j] > Q):
                                continue
                            t = max(early[j], time[x] + D[i, j]
                                    + (SERVICE if i else 0))
                            if t > late[j]:
                                continue
                            c = cost[x] + D[i, j] - u[j]
                            m = (seen[x] & near[j]) | (1 << j)
                            l, k = load[x] + q[j], int(t / step)
                            beaten = False
                            for h in range(k, -1, -1):
                                if least[j, h] > c + 1e-9:
                                    break  # nothing cheap enough below
                                y = first[j, h]
                                while y >= 0:
                                    tests += 1
                                    if (cost[y] <= c + 1e-9 and time[y] <= t
                                            and load[y] <= l
                                            and seen[y] & m == seen[y]):
                                        beaten = True
                                        break
                                    y = link[y]
                                if beaten:
                                    break
                            if beaten:
                                continue
                            cost[size], time[size] = c, t
                            load[size], seen[size] = l, m
                            link[size], first[j, k] = first[j, k], size
                            for h in range(k, B):
                                if least[j, h] <= c:
                                    break
                                least[j, h] = c
                            size += 1
                            if size == CAP:
                                return best, size, tests
                            again = again or k == b
                            if t + SERVICE + D[j, 0] <= H:
                                best = min(best, c + D[j, 0])
                    x = link[x]
    return best, size, tests

# [main]
if __name__ == "__main__":
    import time as clock
    Q = 200
    print("step  best cost   labels        tests  tests/label  seconds")
    for seed in (1, 2):
        D, a, b, q, u = instance(seed=seed)
        near = np.array([sum(1 << int(k) for k in np.argsort(D[j])[:8])
                         | 1 << j for j in range(len(q))])
        label(D, a, b, q, u, near, Q, 500.0)
        for step in (1000.0, 200.0, 50.0, 10.0, 2.0):
            t = clock.perf_counter()
            best, size, tests = label(D, a, b, q, u, near, Q, step)
            t = clock.perf_counter() - t
            print(f"{step:4.0f} {best:10.2f} {size:8d} {tests:12d}"
                  f" {tests / size:12.1f} {t:8.2f}")
