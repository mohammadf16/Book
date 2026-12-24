# [main]
from sepidar import dist, SERVICE, DEMAND, CAPACITY, READY, DUE
from ch10_vrptw import travel

def schedule(route):
    """start times and latest feasible start times along a route"""
    start, now, last = [], 0, 0
    for i in route:
        start.append(max(now + travel(last, i), READY[i]))
        now, last = start[-1] + SERVICE, i
    late, nxt, limit = [], 0, DUE[0]
    for i in reversed(route):
        limit = min(DUE[i], limit - travel(i, nxt) - SERVICE)
        late.append(limit)
        nxt = i
    return start, late[::-1]

def best_place(route, c):
    """cheapest feasible position of customer c, constant work per place"""
    if sum(DEMAND[i] for i in route) + DEMAND[c] > CAPACITY:
        return None
    start, late = schedule(route)
    best = None
    full = [0] + route + [0]
    for k in range(len(route) + 1):
        i, j = full[k], full[k + 1]
        ready = start[k - 1] + SERVICE if k else 0
        begin = max(ready + travel(i, c), READY[c])
        reach = begin + SERVICE + travel(c, j)
        limit = late[k] if k < len(route) else DUE[0]
        if begin <= DUE[c] and reach <= limit:
            extra = dist(i, c) + dist(c, j) - dist(i, j)
            if best is None or extra < best[0]:
                best = (extra, k)
    return best

def build(customers):
    """sequential insertion; seed = customer that closes first"""
    left, routes = set(customers), []
    while left:
        seed = min(left, key=lambda c: (DUE[c], c))
        route = [seed]
        left.remove(seed)
        while True:
            options = []
            for c in sorted(left):
                place = best_place(route, c)
                if place:     # saving against serving c alone
                    save = 2 * dist(0, c) - place[0]
                    options.append((save, -c, place[1]))
            if not options:
                break
            _, c, k = max(options)
            route.insert(k, -c)
            left.remove(-c)
        routes.append(route)
    return routes
# [run]
if __name__ == "__main__":
    start, late = schedule([6, 1])
    print("route 6,1  start", start, "latest", late)
    print("customer 3:", best_place([6, 1], 3))
    print("customer 5:", best_place([6, 1], 5))
    routes = build(range(1, 9))
    total = 0
    for r in routes:
        full = [0] + r + [0]
        km = sum(dist(a, b) for a, b in zip(full, full[1:]))
        total += km
        print(r, km, "km", schedule(r)[0])
    print("total", total)
