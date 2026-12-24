# [main]
import time
from ch13_local import moves, apply, ALL
from ch14_anneal import cost

def links(R):
    return {frozenset(e) for r in R for e in zip([0] + r, r + [0])}

def tabu(D, q, Q, R, seconds=0, steps=0, tenure=10, log=False):
    """best move that brings back no recently removed link"""
    now, best, plan = cost(D, R), cost(D, R), R
    until, k, stop = {}, 0, time.perf_counter() + seconds
    while k < steps or time.perf_counter() < stop:
        k += 1
        old, chosen = links(R), None
        for m in sorted(moves(D, q, Q, R, ALL)):
            if abs(m[0]) < 1e-9:
                continue                       # skip sideways moves
            new = apply(R, *m[1:])
            fresh = links(new) - old
            free = all(until.get(e, 0) < k for e in fresh)
            if free or now + m[0] < best - 1e-9:       # aspiration
                chosen = m, new
                break
        if chosen is None:
            break
        m, R = chosen
        for e in old - links(R):
            until[e] = k + tenure
        now += m[0]
        if now < best - 1e-9:
            best, plan = now, R
        if log:
            print(f"{k:2d} {m[1]:9s}{m[0]:+4d} ->{now:4d}", R)
    return plan, k
# [run]
if __name__ == "__main__":
    from sepidar import dist, DEMAND, CAPACITY
    D = [[dist(i, j) for j in range(9)] for i in range(9)]
    tabu(D, DEMAND, CAPACITY, [[8, 6], [2, 4], [7, 5, 3, 1]],
         steps=8, tenure=3, log=True)
