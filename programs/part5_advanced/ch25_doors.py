"""A customer with several doors: streets, lockers, choices."""
from math import inf

# [main]
def best_trip(options, d, depot=0):
    """options[c] = list of (enter, leave, work) for customer c.
    Returns cost[mask] and trip[mask] for every set of customers."""
    end = {}                      # (mask, customer, door) -> (cost, steps)
    for c, doors in enumerate(options):
        for k, (a, b, work) in enumerate(doors):
            end[1 << c, c, k] = d[depot][a] + work, ((c, k),)
    full = (1 << len(options)) - 1
    for mask in range(1, full + 1):
        for c, doors in enumerate(options):
            if not mask >> c & 1 or mask == 1 << c:
                continue
            rest = mask ^ 1 << c
            for k, (a, b, work) in enumerate(doors):
                end[mask, c, k] = min(
                    (end[rest, p, q][0] + d[options[p][q][1]][a] + work,
                     end[rest, p, q][1] + ((c, k),))
                    for p in range(len(options)) if rest >> p & 1
                    for q in range(len(options[p])))
    cost, trip = {0: 0}, {0: ()}
    for (mask, c, k), (v, steps) in end.items():
        v += d[options[c][k][1]][depot]
        if v < cost.get(mask, inf):
            cost[mask], trip[mask] = v, steps
    return cost, trip

def split(cost, weight, capacity):
    """cheapest way to divide all customers over any number of vans"""
    full = max(cost)
    best = {0: (0, [])}
    for mask in range(1, full + 1):
        low, sub, found = mask & -mask, mask, (inf, [])
        while sub:                               # all subsets of mask
            if sub & low and sum(w for i, w in enumerate(weight)
                                 if sub >> i & 1) <= capacity:
                c, plan = best[mask ^ sub]
                found = min(found, (c + cost[sub], plan + [sub]))
            sub = (sub - 1) & mask
        best[mask] = found
    return best[full]
# [/main]
