"""One van, eight customers with a prize: whom do we visit?"""
from math import inf
from sepidar import dist

PRIZE = [0, 5, 3, 6, 4, 9, 8, 2, 5]
N = len(PRIZE)

# [tours]
def shortest_tours(d=dist, n=N):
    """tour[mask]: shortest closed trip from 0 through the set `mask`"""
    end = {(1 << i, i): d(0, i) for i in range(1, n)}
    for mask in range(2, 1 << n, 2):             # bit 0 (depot) is unused
        for i in range(1, n):
            if mask >> i & 1 and mask != 1 << i:
                rest = mask ^ 1 << i
                end[mask, i] = min(end[rest, k] + d(k, i)
                                   for k in range(1, n) if rest >> k & 1)
    tour = {0: 0}
    for (mask, i), km in end.items():
        tour[mask] = min(tour.get(mask, inf), km + d(i, 0))
    return tour
# [/tours]

def members(mask):
    return [i for i in range(N) if mask >> i & 1]

def prize(mask):
    return sum(PRIZE[i] for i in members(mask))

# [models]
def orienteering(tour, limit):
    """most prize with at most `limit` km"""
    return max((prize(m), -tour[m], m) for m in tour if tour[m] <= limit)

def team(tour, limit, vans=2):
    """the same with several vans; table over the served set"""
    ok = [m for m in tour if tour[m] <= limit]
    best = {0: []}
    for _ in range(vans):
        new = dict(best)
        for done, plan in best.items():
            for m in ok:
                if m & done == 0 and m:
                    new.setdefault(done | m, plan + [members(m)])
        best = new
    top = max(best, key=lambda m: (prize(m), -sum(
        tour[sum(1 << i for i in r)] for r in best[m])))
    return prize(top), best[top]

def profitable(tour, value):
    """largest profit: value x prize - km"""
    return max((value * prize(m) - tour[m], -tour[m], m) for m in tour)

def quota(tour, need):
    """shortest trip that collects at least `need`"""
    return min((tour[m], m) for m in tour if prize(m) >= need)
# [/models]

def greedy(tour, limit):
    """add the customer with the best prize per extra km"""
    mask = 0
    while True:
        gain = [(PRIZE[i] / max(tour[mask | 1 << i] - tour[mask], .1), i)
                for i in range(1, N) if not mask >> i & 1
                and tour[mask | 1 << i] <= limit]
        if not gain:
            return prize(mask), -tour[mask], mask
        mask |= 1 << max(gain)[1]

if __name__ == "__main__":
    tour = shortest_tours()
    print("all customers:", tour[(1 << N) - 2], "km, prize", sum(PRIZE))
    for limit in (20, 30, 40, 50, 60):
        p, km, m = orienteering(tour, limit)
        g, gkm, gm = greedy(tour, limit)
        print(f"limit {limit}: prize {p:2d} {-km} km {members(m)}")
        print(f"    greedy: prize {g:2d} {members(gm)}")
    print("two vans, 40 km each:", *team(tour, 40))
    for value in (1.6, 1.7, 1.8, 2):
        v, km, m = profitable(tour, value)
        print(f"value {value}: profit {v:.1f}, {-km} km, {members(m)}")
    for need in (20, 30, 40):
        km, m = quota(tour, need)
        print("quota", need, "->", km, "km", members(m))
