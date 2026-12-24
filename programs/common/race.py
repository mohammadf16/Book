"""Ten random instances shared by chapters 12-15 (the 'race')."""
import random
from math import hypot

N, Q = 60, 70                                    # customers, capacity

def instance(seed):
    rng = random.Random(seed)
    xy = [(rng.randint(30, 70), rng.randint(30, 70))]
    xy += [(rng.randint(0, 100), rng.randint(0, 100)) for _ in range(N)]
    q = [0] + [rng.randint(1, 19) for _ in range(N)]
    D = [[hypot(a - x, b - y) for x, y in xy] for a, b in xy]
    return xy, q, D

def length(D, plan):
    return sum(D[a][b] for r in plan if r
               for a, b in zip([0] + r, r + [0]))

def check(q, plan):
    """every customer once, no overloaded vehicle"""
    assert sorted(c for r in plan for c in r) == list(range(1, len(q)))
    assert all(sum(q[c] for c in r) <= Q for r in plan)
