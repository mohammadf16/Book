"""A small routing policy that learns from its own tours (REINFORCE)."""
import time
import numpy as np
from numba import njit
from ch12_savings import savings
from ch16_qroute import BEST
from race import instance, length

# [policy]
@njit
def drive(D, q, Q, w, greedy):
    """build one plan customer by customer.  The score of customer j is
    w . (distance, distance to depot, load share); returns the length,
    the log-gradient and the sequence (0 = back at the depot)"""
    n = len(q)
    scale = D[0].mean()
    free = q > 0
    grad, order = np.zeros(3), []
    i, left, km = 0, Q, 0.0
    while free.any():
        can = [j for j in range(1, n) if free[j] and q[j] <= left]
        if len(can) == 0:                        # nothing fits: go home
            km += D[i, 0]
            i, left = 0, Q
            order.append(0)
            continue
        f = np.empty((len(can), 3))
        for k, j in enumerate(can):
            f[k] = D[i, j] / scale, D[0, j] / scale, q[j] / left
        s = f @ w
        p = np.exp(s - s.max())
        p /= p.sum()
        if greedy:
            k = int(np.argmax(p))
        else:
            k = min(np.searchsorted(np.cumsum(p), np.random.random()),
                    len(can) - 1)
        grad += f[k] - p @ f
        j = can[k]
        km += D[i, j]
        i, left = j, left - q[j]
        free[j] = False
        order.append(j)
    return km + D[i, 0], grad, order

# [train]
@njit
def field(n, Q, clusters):
    """a random instance like the race, or with customers in clusters"""
    xy = np.random.randint(0, 101, (n + 1, 2)).astype(np.float64)
    if clusters:
        c = np.random.randint(10, 91, (clusters, 2))
        for i in range(1, n + 1):
            k = np.random.randint(0, clusters)
            xy[i] = c[k, 0] + np.random.normal(0, 4), \
                c[k, 1] + np.random.normal(0, 4)
    xy[0] = np.random.randint(30, 71), np.random.randint(30, 71)
    q = np.random.randint(1, 20, n + 1)
    q[0] = 0
    D = np.empty((n + 1, n + 1))
    for i in range(n + 1):
        dx, dy = xy[i, 0] - xy[:, 0], xy[i, 1] - xy[:, 1]
        D[i] = np.sqrt(dx ** 2 + dy ** 2)
    return D, q

@njit
def train(steps, batch, tries, rate, seed):
    np.random.seed(seed)
    w, log = np.zeros(3), []
    for t in range(steps):
        g, mean = np.zeros(3), 0.0
        for _ in range(batch):
            D, q = field(60, 70, 0)
            runs = [drive(D, q, 70, w, False) for _ in range(tries)]
            base = sum([r[0] for r in runs]) / tries
            for km, grad, _ in runs:  # shorter than average: more
                g -= (km - base) / base * grad / (batch * tries)
            mean += base / batch
        w = w + rate * g
        if t in (0, 9, 99, steps - 1):
            log.append((t + 1, mean, w.copy()))
    return w, log

@njit
def sample(D, q, Q, w, tries):
    return min([drive(D, q, Q, w, False)[0] for _ in range(tries)])

# [main]
def compare(cases, Q, w):
    nn = np.array([-20.0, 0, 0])                 # nearest neighbour
    v = np.zeros(5)
    for D, q in cases:
        v += (drive(D, q, Q, nn, True)[0], drive(D, q, Q, w, True)[0],
              sample(D, q, Q, w, 200),
              length(D.tolist(),
                     savings(lambda i, j: D[i, j], q.tolist(), Q)),
              0)
    return v[:4] / len(cases)

@njit
def draw(k, n, Q, clusters, seed):
    np.random.seed(seed)
    return [field(n, Q, clusters) for _ in range(k)]

if __name__ == "__main__":
    t = time.perf_counter()
    w, log = train(1500, 16, 16, 20.0, 1)
    for step, mean, now in log:
        print(f"step {step:5d}  mean length {mean:7.1f}  w =", now.round(2))
    print(f"training {time.perf_counter() - t:.0f} s")
    race = [(np.array(D), np.array(q)) 
            for _, q, D in map(instance, range(1, 11))]
    print("                       nearest  learned  best of 200  savings")
    for name, cases, Q in (
            ("race (n=60)", race, 70),
            ("same kind, n=200", draw(10, 200, 70, 0, 7), 70),
            ("clusters, n=60", draw(10, 60, 70, 5, 8), 70),
            ("long routes, Q=250", draw(10, 60, 250, 0, 9), 250)):
        v = compare(cases, Q, w)
        print(f"{name:22s}{v[0]:8.1f} {v[1]:8.1f} {v[2]:12.1f} {v[3]:8.1f}")
    print("best known on the race:", round(sum(BEST) / 10, 1))
