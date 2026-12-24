"""Making column generation faster: 120 customers, about 15 per route."""
import random
import time
from math import hypot
import numpy as np
from numba import njit
from ch17_race import Master, length, walk

N, Q = 120, 150

def field(seed):
    """like the race, but with more customers and larger vehicles"""
    rng = random.Random(1000 + seed)
    xy = [(rng.randint(30, 70), rng.randint(30, 70))]
    xy += [(rng.randint(0, 100), rng.randint(0, 100)) for _ in range(N)]
    q = [0] + [rng.randint(1, 19) for _ in range(N)]
    D = [[hypot(a - x, b - y) for x, y in xy] for a, b in xy]
    return np.array(q), np.array(D)

# [table]
@njit
def table(D, q, u, before):
    """q-routes without immediate return; before[j] lists the customers
    that may stand directly before j (all of them = exact)"""
    n = len(q)
    cost = np.full((2, Q + 1, n), 1e9)
    pred = np.full((2, Q + 1, n), -1)
    for load in range(1, Q + 1):
        for j in range(1, n):
            rest = load - q[j]
            if rest == 0:
                cost[0, load, j], pred[0, load, j] = D[0, j] - u[j], 0
            if rest <= 0:
                continue
            for i in before[j]:
                k = 1 if pred[0, rest, i] == j else 0
                v = cost[k, rest, i] + D[i, j] - u[j]
                if v < cost[0, load, j]:
                    cost[1, load, j] = cost[0, load, j]
                    pred[1, load, j] = pred[0, load, j]
                    cost[0, load, j], pred[0, load, j] = v, i
                elif v < cost[1, load, j]:
                    cost[1, load, j], pred[1, load, j] = v, i
    return cost, pred

# [clean]
def clean(master, keep):
    """throw away the columns with the largest reduced costs"""
    rc = np.array(master.lp.getSolution().col_dual)
    drop = np.sort(np.argsort(rc)[keep:]).astype(np.int32)
    master.lp.deleteCols(len(drop), drop)
    gone = set(drop.tolist())
    master.routes = [r for k, r in enumerate(master.routes)
                     if k not in gone]

# [loop]
def generate(D, q, alpha=0.0, few=0, per_end=1, start=(), one=False,
             room=0):
    """alpha: weight of the best prices so far (0 = no smoothing);
    few: size of the short lists used first (0 = exact pricing only);
    per_end: columns for every last customer; one: a single column;
    room: most columns kept in the linear model (0 = keep all)"""
    n, K = len(q), -(-q.sum() // Q)
    most = -(-2 * q.sum() // Q)                # vehicles of a best plan
    master = Master(n, K)
    for route in [[i] for i in range(1, n)] + list(start):
        master.add(length(D, route), route)
    lists = [[i for i in np.argsort(D[j]) if i not in (0, j)]
             for j in range(n)]
    full = np.array([row[:n - 2] for row in lists])
    short, fast = full[:, :few], few > 0
    best, centre, log, clock = -1e9, None, [], time.time()
    info = dict(rounds=0, exact=0, miss=0, lp=0.0)
    while True:
        t = time.time()
        value, u = master.solve()
        info["rounds"] += 1
        if room and len(master.routes) > room:
            clean(master, room // 2)
        info["lp"] += time.time() - t
        w = u if centre is None else alpha * centre + (1 - alpha) * u
        while True:
            cost, pred = table(D, q, w, short if fast else full)
            closed = cost[0] + D[:, 0] - w[0]
            info["exact"] += not fast
            new = 0
            ends = [(l, j) for j in range(1, n)
                    for l in np.argsort(closed[:, j])[:per_end]]
            if one:
                ends = [np.unravel_index(closed.argmin(), closed.shape)]
            for load, j in ends:
                if closed[load, j] > 1e6:
                    continue
                route = walk(pred, q, load, j)
                c = length(D, route)
                if c - u[0] - sum(u[i] for i in route) < -1e-6:
                    master.add(c, route)       # judged by the prices u
                    new += 1
            if not fast:
                bound = w[1:].sum() + K * w[0] + most * min(0, closed.min())
                if bound > best:
                    best, centre = bound, w if alpha else None
            log.append((info["rounds"], value, best))
            if new:
                break
            if fast:
                fast = False                   # from now on exact
            elif w is not u:
                w = u                          # wrong prices: ask again
                info["miss"] += 1
            else:
                info.update(columns=len(master.routes), log=log,
                            time=time.time() - clock, value=value, u=u,
                            master=master)
                return info

# [main]
if __name__ == "__main__":
    from ch12_savings import savings
    generate(*field(1)[::-1])                  # compile first
    runs = [("one column", dict(one=True)), ("one per end", {}),
            ("three per end", dict(per_end=3)),
            ("smoothing 0.5", dict(alpha=0.5)),
            ("smoothing 0.8", dict(alpha=0.8)),
            ("smoothing 0.9", dict(alpha=0.9)),
            ("short lists 10", dict(few=10)),
            ("savings start", dict(start=True)),
            ("room 1200", dict(room=1200)),
            ("0.8 and room", dict(alpha=0.8, room=1200))]
    print("method           rounds  exact  columns   LP s  total s")
    for name, options in runs:
        rows = []
        for s in range(1, 6):
            q, D = field(s)
            if "start" in options:
                options["start"] = savings(
                    lambda i, j: D[i, j], q, Q)
            r = generate(D, q, **options)
            rows.append([r[k] for k in
                         ("rounds", "exact", "columns", "lp", "time")])
        a, b, c, d, e = np.mean(rows, axis=0)
        print(f"{name:15s} {a:7.0f} {b:6.0f} {c:8.0f} {d:6.2f} {e:8.2f}",
              flush=True)
