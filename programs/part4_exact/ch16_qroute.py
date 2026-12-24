"""Lower bounds for the race: Lagrangian relaxation with q-routes."""
import numpy as np
from numba import njit
from race import instance, Q

INF = 1e9

# [qroute]
@njit
def qroutes(D, q, u, no_return):
    """cost[k, load, j]: cheapest walk 0 -> j with this total load.
    k = 0 is the best walk, k = 1 the best one with another predecessor"""
    n = len(q)
    cost = np.full((2, Q + 1, n), INF)
    pred = np.full((2, Q + 1, n), -1)
    for load in range(1, Q + 1):
        for j in range(1, n):
            rest = load - q[j]
            if rest == 0:
                cost[0, load, j], pred[0, load, j] = D[0, j] - u[j], 0
            for i in range(1, n):
                if rest <= 0 or i == j:
                    continue
                k = 1 if no_return and pred[0, rest, i] == j else 0
                v = cost[k, rest, i] + D[i, j] - u[j]
                if v < cost[0, load, j]:
                    cost[1, load, j] = cost[0, load, j]
                    pred[1, load, j] = pred[0, load, j]
                    cost[0, load, j], pred[0, load, j] = v, i
                elif v < cost[1, load, j]:
                    cost[1, load, j], pred[1, load, j] = v, i
    return cost, pred

def visits(pred, q, load, j, no_return, count):
    """walk back and count how often each customer is served"""
    k = 0
    while j > 0:
        count[j] += 1
        i, rest = pred[k, load, j], load - q[j]
        k = int(no_return and i > 0 and pred[0, rest, i] == j)
        load, j = rest, i

# [bound]
def lagrange(D, q, u, no_return):
    """value of the relaxation and the visit counts of its solution"""
    cost, pred = qroutes(D, q, u, no_return)
    closed = cost[0] + D[:, 0]                 # return to the depot
    f, last = closed.min(1), closed.argmin(1)  # best route per load
    total = int(q.sum())                       # the loads must add up
    g, choice = np.zeros(total + 1), np.zeros(total + 1, int)
    for t in range(1, total + 1):
        a = np.arange(1, min(Q, t) + 1)
        v = f[a] + g[t - a]
        choice[t], g[t] = a[v.argmin()], v.min()
    count, t = np.zeros(len(q)), total
    while t:
        load = choice[t]
        visits(pred, q, load, last[load], no_return, count)
        t -= load
    return g[total] + u.sum(), count

def ascent(D, q, upper, no_return, steps=400):
    u = 2 * D[0] * q / Q                       # start: share of the trip
    best, best_u, theta, stall, log = -1.0, u, 1.0, 0, []
    for _ in range(steps):
        value, count = lagrange(D, q, u, no_return)
        if value > best + 1e-4:
            best, best_u, stall = value, u, 0
        else:
            stall += 1
            if stall == 15:                    # go back, smaller steps
                theta, stall, u = theta / 2, 0, best_u
        log.append(best)
        g = 1 - count
        g[0] = 0
        if not g.any():
            break
        u = u + theta * (upper - value) / (g @ g) * g
    return best, best_u, log

# [main]
BEST = [1303.6, 1054.6, 1133.8, 1005.3, 1141.7,
        1217.3, 1118.1, 1031.7, 1206.8, 1128.9]

if __name__ == "__main__":
    total = np.zeros(4)
    print("no  best  capacity  q-route  no-return  gap%")
    for s in range(1, 11):
        _, q, D = instance(s)
        q, D = np.array(q), np.array(D)
        simple = 2 * (D[0] * q).sum() / Q
        a = ascent(D, q, BEST[s - 1], False)[0]
        b = ascent(D, q, BEST[s - 1], True)[0]
        row = np.array([simple, a, b, 100 * (1 - b / BEST[s - 1])])
        total += row / 10
        print(f"{s:2d} {BEST[s-1]:7.1f} {simple:7.1f} {a:8.1f} {b:8.1f}"
              f" {row[3]:8.1f}")
    print(f"mean {sum(BEST)/10:6.1f} {total[0]:7.1f} {total[1]:8.1f}"
          f" {total[2]:8.1f} {total[3]:8.1f}")
