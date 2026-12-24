"""Removing arcs by reduced cost, and a memory that grows on demand."""
import time
import numpy as np
from ch16_qroute import BEST, qroutes
from ch17_race import generate, length
from ch18_label import neighbours, price, solve
from race import instance, Q

# [arcs]
def through(C, q, u):
    """T[i, j]: least reduced cost of a walk that uses the arc i -> j
    (u is included; C symmetric, no immediate return inside a half)"""
    half = np.minimum.accumulate(qroutes(C, q, u, True)[0][0], axis=0)
    n = len(q)
    T = np.full((n, n), np.inf)
    T[0, 1:] = T[1:, 0] = C[0, 1:] + half[Q, 1:] - u[0]
    for l in range(1, Q):                      # load up to i, then the rest
        both = half[l][:, None] + C + half[Q - l][None, :] - u[0]
        T[1:, 1:] = np.minimum(T[1:, 1:], both[1:, 1:])
    np.fill_diagonal(T, np.inf)
    return T

# [memory]
def cycles(route):
    """pairs (customer, stops between two of its visits)"""
    last = {}
    for k, i in enumerate(route):
        if i in last:
            yield i, route[last[i] + 1:k]
        last[i] = k

def grow(D, q, k, start):
    """start with k neighbours and remember only what the LP repeats"""
    near = neighbours(D, k)
    value, u, master, rounds, _ = solve(D, q, near, start)
    first, steps = value, 0
    while True:
        x = np.array(master.lp.getSolution().col_value)
        old = near.copy()
        for route, v in zip(master.routes, x):
            if v > 1e-6:
                for i, between in cycles(route):
                    for j in between:
                        near[j] |= 1 << i
        if (near == old).all():
            size = np.mean([bin(int(m)).count("1") for m in near[1:]])
            return first, value, size, steps
        value, u, master, _, _ = solve(D, q, near, master.routes)
        steps += 1

# [main]
if __name__ == "__main__":
    print("     fixed bound  arcs left | memory 4   grown"
          "  steps  size  seconds")
    rows = []
    for s in range(1, 11):
        _, q, D = instance(s)
        q, D = np.array(q), np.array(D)
        value, u, m = generate(D, q, [[i] for i in range(1, 61)])
        near = neighbours(D, 8)
        better, w, *_ = solve(D, q, near, m.routes)
        gap = BEST[s - 1] - better
        left = 100 * (through(D, q, w) < gap).sum() / (61 * 60)
        t = time.time()
        first, last, size, steps = grow(D, q, 4, m.routes)
        t = time.time() - t
        rows.append((100 - 100 * better / BEST[s - 1], left,
                     100 - 100 * first / BEST[s - 1],
                     100 - 100 * last / BEST[s - 1], steps, size, t))
        a, b, c, d, e, f, g = rows[-1]
        print(f"{s:2d}   gap {a:4.2f}%   {b:6.1f}%   |  {c:4.2f}%   {d:4.2f}%"
              f"  {e:4d}   {f:4.1f}  {g:6.1f}", flush=True)
    print("mean", " ".join(f"{v:.2f}" for v in np.mean(rows, axis=0)))
