# [main]
from fractions import Fraction

ARCS = {(1, 2): (2, 6), (1, 3): (5, 2), (2, 4): (3, 7), (2, 3): (1, 3),
        (3, 4): (6, 2), (3, 5): (7, 6), (4, 5): (2, 3), (4, 6): (9, 2),
        (5, 6): (2, 4)}                        # arc: (cost, time)

def cheapest(price):
    """best path 1..6 when an arc costs cost + price * time"""
    best = {1: (0, 0, 0)}                      # length, cost, time
    for (i, j), (c, t) in sorted(ARCS.items()):
        z, cc, tt = best[i]
        new = (z + c + price * t, cc + c, tt + t)
        best[j] = min(best.get(j, new), new)
    return best[6][1:]

def dual(limit):
    """the best price is where a fast and a slow path cost the same"""
    fast, slow = cheapest(10**6), cheapest(0)
    if fast[1] > limit:
        raise ValueError("no path is that fast")
    if slow[1] <= limit:                       # the limit does not bind
        return Fraction(slow[0]), slow
    while True:
        price = Fraction(fast[0] - slow[0], slow[1] - fast[1])
        c, t = cheapest(price)
        bound = c + price * (t - limit)
        print("  price", price, "path", (c, t),
              "bound", round(float(bound), 3))
        if c + price * t == fast[0] + price * fast[1]:
            return bound, fast                 # no path below this line
        if t > limit:
            slow = (c, t)
        else:
            fast = (c, t)

for limit in (10, 12, 15):
    print("limit", limit)
    bound, path = dual(limit)
    print("  best bound", float(bound), "feasible path", path)
