# [main]
def cheapest(d, route, c):
    """(extra length, position) of the best place for c"""
    full = [0] + route + [0]
    return min((d(a, c) + d(c, b) - d(a, b), k)
               for k, (a, b) in enumerate(zip(full, full[1:])))

def insert_all(d, q, Q, routes, left, regret=0, log=False):
    """regret = 0: cheapest first, k >= 2: regret-k; returns left-overs"""
    left = sorted(left)
    while left:
        best = None
        for c in left:
            place = sorted(cheapest(d, r, c) + (m,)
                           for m, r in enumerate(routes)
                           if sum(q[i] for i in r) + q[c] <= Q)
            if not place:
                continue
            cost = [p[0] for p in place]
            cost += [1e6] * (regret - len(cost))   # few choices: urgent
            urgency = sum(v - cost[0] for v in cost[1:regret])
            key = (-urgency, cost[0])
            if best is None or key < best[0]:
                best = (key, c, place[0])
        if best is None:
            return left
        _, c, (extra, k, m) = best
        routes[m].insert(k, c)
        left.remove(c)
        if log:
            print(f"   {c} into route {m + 1}, +{extra}:", routes[m])
    return []
# [run]
if __name__ == "__main__":
    from sepidar import dist, DEMAND, CAPACITY, route_length
    for regret in (0, 2):
        routes = [[2], [3], [7]]
        print("regret", regret)
        left = insert_all(dist, DEMAND, CAPACITY, routes,
                          {1, 4, 5, 6, 8}, regret, log=True)
        km = sum(map(route_length, routes))
        print("  left over", left, " length", km)
