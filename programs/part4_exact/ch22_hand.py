"""All plans of the running example within a given gap of the bound."""
from itertools import combinations, permutations
from sepidar import CAPACITY, DEMAND, dist

PRICE = [0, 7, 7, 8, 13, 23, 27, 8, 7]         # they add up to 100

# [main]
def km(route):
    return sum(dist(a, b) for a, b in zip((0,) + route, route + (0,)))

groups = {}
for size in range(1, 9):
    for S in combinations(range(1, 9), size):
        if sum(DEMAND[i] for i in S) <= CAPACITY:
            groups[S] = min(map(km, permutations(S)))
rc = {S: groups[S] - sum(PRICE[i] for i in S) for S in groups}

def plans(left, budget, pool):
    """every partition whose reduced costs stay within the budget"""
    if not left:
        yield []
        return
    first = min(left)
    for S in pool:
        if first in S and set(S) <= left and rc[S] <= budget:
            for rest in plans(left - set(S), budget - rc[S], pool):
                yield [S] + rest

print(len(groups), "groups, lowest reduced cost", min(rc.values()))
for gap in (4, 6, 10):
    pool = [S for S in groups if rc[S] <= gap]
    found = sorted((sum(groups[S] for S in p), p)
                   for p in plans(set(range(1, 9)), gap, pool))
    print(f"up to {100 + gap} km: {len(pool)} groups, {len(found)} plans")
for cost, plan in found:
    print(" ", cost, *("".join(map(str, S)) for S in plan))
