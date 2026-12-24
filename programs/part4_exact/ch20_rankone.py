"""Rank-1 cuts on more than three rows, with and without limited memory."""
from fractions import Fraction as F
from itertools import combinations, permutations
from math import floor

BEST = {3: [(F(1, 2),) * 3],                     # undominated multipliers
        4: [(F(2, 3), F(1, 3), F(1, 3), F(1, 3))],
        5: [(F(1, 3),) * 5, (F(1, 2),) * 5,
            (F(1, 2), F(1, 2), F(1, 4), F(1, 4), F(1, 4)),
            (F(3, 4), F(1, 4), F(1, 4), F(1, 4), F(1, 4)),
            (F(3, 5), F(2, 5), F(2, 5), F(1, 5), F(1, 5)),
            (F(2, 3), F(2, 3), F(1, 3), F(1, 3), F(1, 3)),
            (F(3, 4), F(3, 4), F(1, 2), F(1, 2), F(1, 4))]}

# [coefficient]
def coefficient(route, p, memory=None):
    """walk along the route; the state is dropped outside the memory"""
    state, total = F(0), 0
    for i in route:
        if memory is not None and i not in memory:
            state = F(0)
        state += p.get(i, 0)
        if state >= 1:
            state, total = state - 1, total + 1
    return total

def separate(plan, rows, eps=1e-9):
    """plan: {route: value}; most violated cut on this many rows"""
    customers = sorted({i for r in plan for i in r})
    best = (0, None, None)
    for S in combinations(customers, rows):
        for shape in BEST[rows]:
            for m in set(permutations(shape)):
                p = dict(zip(S, m))
                left = sum(x * coefficient(r, p) for r, x in plan.items())
                gap = float(left - floor(sum(m)))
                if gap > best[0] + eps:
                    best = (gap, p, floor(sum(m)))
    return best

# [main]
def smallest_memory(plan, p):
    """nodes between two members of C on the routes in use"""
    keep = set(p)
    for r, x in plan.items():
        if x > 0 and coefficient(r, p) > 0:
            at = [k for k, i in enumerate(r) if i in p]
            keep |= set(r[at[0]:at[-1] + 1])
    return keep

if __name__ == "__main__":
    h, q = F(1, 2), F(1, 4)
    first = {(1, 2): F(1, 3), (1, 3): F(1, 3), (1, 4): F(1, 3),
             (2, 3, 4): F(2, 3)}
    second = {(1, 2): q, (1, 3): q, (1, 4): q, (1,): q, (2, 3, 4): h,
              (2,): q, (3,): q, (4,): q}
    for name, plan in (("first", first), ("second", second)):
        for rows in (3, 4):
            gap, p, rhs = separate(plan, rows)
            text = {i: str(v) for i, v in p.items()} if p else None
            print(f"{name}, {rows} rows: violation {gap:.3f}  {text}")
    p = {1: h, 2: h, 3: h}
    for r in ((1, 7, 2, 5), (1, 7, 8, 2), (7, 1, 2, 8, 3), (1, 9, 2)):
        print(r, "full", coefficient(r, p), " memory {1,2,3,7}",
              coefficient(r, p, {1, 2, 3, 7}))
