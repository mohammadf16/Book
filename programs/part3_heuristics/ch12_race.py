# [main]
import time
from race import instance, length, check, Q
from ch08_heuristics import nearest_neighbour, insertion, two_opt
from ch12_savings import savings
from ch12_sweep import by_angle, sweep, petals

def tidy(D, plan):
    """2-opt inside every route"""
    out = []
    for r in plan:
        S = [0] + r
        t = two_opt([[D[a][b] for b in S] for a in S], list(range(len(S))))
        k = t.index(0)
        out.append([S[v] for v in t[k + 1:] + t[:k]])
    return out

def methods(xy, q, D):
    d = lambda i, j: D[i][j]
    cost = lambda S: length(D, [list(S)])
    ring = by_angle(xy)
    tour = nearest_neighbour(D)[1:]
    big = two_opt(D, insertion(D, far=True))
    k = big.index(0)
    big = big[k + 1:] + big[:k]
    yield "nearest neighbour", lambda: sweep(tour, q, Q)
    yield "sweep, one start", lambda: sweep(ring, q, Q)
    yield "sweep, all starts", lambda: min(
        (sweep(ring[s:] + ring[:s], q, Q) for s in range(len(ring))),
        key=lambda p: length(D, tidy(D, p)))
    yield "petals", lambda: petals(ring, q, Q, cost)[1]
    yield "tour then split", lambda: petals(big, q, Q, cost)[1]
    yield "savings", lambda: savings(d, q, Q)
    yield "savings, 21 shapes", lambda: min(
        (savings(d, q, Q, k / 10) for k in range(21)),
        key=lambda p: length(D, p))
# [run]
if __name__ == "__main__":
    total, clock = {}, {}
    for seed in range(1, 11):
        xy, q, D = instance(seed)
        for name, run in methods(xy, q, D):
            start = time.perf_counter()
            plan = tidy(D, run())
            clock[name] = clock.get(name, 0) + time.perf_counter() - start
            check(q, plan)
            row = total.setdefault(name, [0, 0])
            row[0] += length(D, plan) / 10
            row[1] += len(plan) / 10
    for name, (km, cars) in total.items():
        print(f"{name:20s}{km:9.1f}{cars:7.1f} {clock[name] / 10:7.2f} s")
