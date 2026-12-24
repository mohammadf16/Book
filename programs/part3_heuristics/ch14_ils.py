# [main]
import time
import random
from ch13_local import descend
from ch14_anneal import cost

def split(D, q, Q, tour):
    """best cut of one giant tour (chapter 6)"""
    n = len(tour)
    value, cut = [0] + [float("inf")] * n, [0] * (n + 1)
    for i in range(n):
        load, km = 0, 0
        for j in range(i + 1, n + 1):
            c = tour[j - 1]
            load += q[c]
            if load > Q:
                break
            km += D[0][c] if j == i + 1 else D[tour[j - 2]][c]
            if value[i] + km + D[c][0] < value[j]:
                value[j], cut[j] = value[i] + km + D[c][0], i
    plan, j = [], n
    while j:
        plan.append(tour[cut[j]:j])
        j = cut[j]
    return plan

def kick(D, q, Q, plan, rng):
    """double bridge on the giant tour of the shuffled routes, then split"""
    plan = [r[::rng.choice((1, -1))] for r in plan]
    rng.shuffle(plan)
    tour = [c for r in plan for c in r]
    w = min(12, len(tour) - 1)                   # window for the cuts
    i = rng.randrange(len(tour) - w)
    a, b, c = sorted(rng.sample(range(i, i + w + 1), 3))
    return split(D, q, Q, tour[:a] + tour[b:c] + tour[a:b] + tour[c:])

def iterated(D, q, Q, R, seconds, seed=0, slack=0.005):
    rng, k = random.Random(seed), 0
    now = best = descend(D, q, Q, R)[0]
    stop = time.perf_counter() + seconds
    while time.perf_counter() < stop:
        k += 1
        new = descend(D, q, Q, kick(D, q, Q, now, rng), first=True)[0]
        if cost(D, new) < cost(D, now) + slack * cost(D, best):
            now = new
        if cost(D, new) < cost(D, best) - 1e-9:
            best = new
    return best, k
