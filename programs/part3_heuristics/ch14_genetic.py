# [main]
import time
import random
from ch13_local import descend
from ch14_anneal import cost
from ch14_ils import split

def crossover(p1, p2, rng):
    """order crossover: a slice of p1, the rest in the order of p2"""
    n = len(p1)
    i, j = sorted(rng.sample(range(n), 2))
    keep = set(p1[i:j + 1])
    rest = [c for c in p2[j + 1:] + p2[:j + 1] if c not in keep]
    k = n - 1 - j
    return rest[k:] + p1[i:j + 1] + rest[:k]

def links(plan):
    return {frozenset(e) for r in plan for e in zip([0] + r, r + [0])}

def genetic(D, q, Q, seconds, seed=0, size=20):
    rng, k = random.Random(seed), 0
    stop = time.perf_counter() + seconds
    C, pop = list(range(1, len(q))), []          # (cost, plan, links)

    def add(tour):
        plan = descend(D, q, Q, split(D, q, Q, tour), first=True)[0]
        pop.append((cost(D, plan), plan, links(plan)))

    for _ in range(size):
        add(rng.sample(C, len(C)))
    while time.perf_counter() < stop:
        k += 1
        def parent():
            plan = min(rng.sample(pop, 2), key=lambda x: x[0])[1][:]
            rng.shuffle(plan)
            return [c for r in plan for c in r]
        add(crossover(parent(), parent(), rng))
        if len(pop) > 2 * size:                  # keep good and different
            pop.sort(key=lambda x: x[0])
            chosen = []
            for x in pop:
                if all(len(x[2] ^ y[2]) > 6 for y in chosen):
                    chosen.append(x)
            pop[:] = chosen[:size]
            while len(pop) < 2:                  # tiny instances
                add(rng.sample(C, len(C)))
    return min(pop, key=lambda x: x[0])[1], k
