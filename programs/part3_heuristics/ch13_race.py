# [main]
import time
from race import instance, length, check, Q
from ch12_race import methods, tidy
from ch12_savings import savings
from ch13_local import descend, ALL

def add(name, D, q, run):
    start = time.perf_counter()
    plan, steps = run()
    clock[name] = clock.get(name, 0) + (time.perf_counter() - start) / 10
    check(q, plan)
    km[name] = km.get(name, 0) + length(D, plan) / 10
    moves[name] = moves.get(name, 0) + steps / 10

km, clock, moves = {}, {}, {}
for seed in range(1, 11):
    xy, q, D = instance(seed)
    d = lambda i, j: D[i][j]
    for name, build in methods(xy, q, D):
        if name in ("nearest neighbour", "sweep, one start", "savings"):
            R = tidy(D, build())
            add(name + ", start", D, q, lambda: (R, 0))
            for kinds in (("relocate",), ("relocate", "swap"), ALL):
                add(f"{name}, best, {len(kinds)}", D, q,
                    lambda: descend(D, q, Q, R, kinds))
            add(f"{name}, first, 4", D, q,
                lambda: descend(D, q, Q, R, ALL, first=True))
    def restarts():
        runs = [descend(D, q, Q, savings(d, q, Q, k / 20))
                for k in range(41)]
        return min(runs, key=lambda r: length(D, r[0]))
    add("savings, 41 shapes, best, 4", D, q, restarts)
for name in km:
    print(f"{name:29s}{km[name]:8.1f}{moves[name]:6.0f}"
          f"{clock[name]:6.2f} s")
