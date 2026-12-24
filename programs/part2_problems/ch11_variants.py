# [main]
import pulp
from itertools import permutations
from sepidar import XY, DEMAND

N = range(1, len(XY))
PICKUP = [0, 4, 1, 3, 2, 5, 2, 4, 3]         # empties to bring back

def km(points, back=True):
    pairs = zip(points, points[1:] + (points[:1] if back else []))
    return sum(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in pairs)

def fits(route, Q):                          # deliveries only
    return sum(DEMAND[i] for i in route) <= Q

def fits_spd(route, Q):                      # deliveries and pickups
    load = sum(DEMAND[i] for i in route)
    if load > Q:
        return False
    for i in route:
        load += PICKUP[i] - DEMAND[i]
        if load > Q:
            return False
    return True

def columns(Q, test=fits, depots=((0, 0),), back=True, longest=5):
    """cheapest order (and depot) of every feasible customer set"""
    best = {}
    for k in range(1, longest + 1):
        for r in permutations(N, k):
            if test(r, Q):
                for w in depots:
                    c = km([w] + [XY[i] for i in r], back)
                    if c < best.get(frozenset(r), (9999,))[0]:
                        best[frozenset(r)] = (c, r, w)
    return best

def choose(kinds, limit=None):
    """kinds: list of (name, fixed cost, cost per km, columns)"""
    m = pulp.LpProblem("variant", pulp.LpMinimize)
    y = {(n, S): pulp.LpVariable(f"y{a}_{b}", cat="Binary")
         for a, (n, _, _, cols) in enumerate(kinds)
         for b, S in enumerate(cols)}
    m += pulp.lpSum((f + g * cols[S][0]) * y[n, S]
                    for n, f, g, cols in kinds for S in cols)
    for i in N:
        m += pulp.lpSum(y[k] for k in y if i in k[1]) == 1
    if limit:
        m += pulp.lpSum(y.values()) == limit
    m.solve(pulp.PULP_CBC_CMD(msg=0))
    pick = [(n, cols[S]) for n, _, _, cols in kinds for S in cols
            if y[n, S].value() > 0.5]
    return round(pulp.value(m.objective), 1), pick

def show(title, kinds, limit=None):
    cost, pick = choose(kinds, limit)
    print(f"{title}: cost {cost}, km {sum(p[1][0] for p in pick)}")
    for name, (c, r, w) in pick:
        print("    ", name, r, c, "km", "" if w == (0, 0) else f"from {w}")
# [run]
if __name__ == "__main__":
    base = columns(10)
    show("capacitated", [("truck", 150, 4, base)])
    show("with pickups", [("truck", 150, 4, columns(10, fits_spd))])
    show("open routes", [("truck", 150, 4, columns(10, back=False))])
    show("two depots", [("truck", 150, 4,
                         columns(10, depots=((0, 0), (9, 5))))])
    show("mixed fleet", [("small", 90, 3, columns(6)),
                         ("truck", 150, 4, base),
                         ("large", 210, 5, columns(16, longest=6))])
