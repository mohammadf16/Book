"""Where to open depots, when the routes count too."""
from itertools import combinations
from math import inf
from plans import best_orders, best_plan
from sepidar import XY, DEMAND, FIXED, PER_KM

# [main]
SITES = {"west": (0, 0), "north": (8, 7), "south": (6, -5)}
RENT = {"west": 100, "north": 130, "south": 110}         # per day

def road(p, q):
    return abs(p[0] - q[0]) + abs(p[1] - q[1])

def trip_cost(site, route):
    stops = [SITES[site]] + [XY[i] for i in route] + [SITES[site]]
    return FIXED + PER_KM * sum(map(road, stops, stops[1:]))

def with_routes(open_sites):
    """best plan when every van may start at any open depot"""
    def cost(route):
        return min(trip_cost(s, route) for s in open_sites)
    table = best_orders(cost)
    total, plan = min(best_plan(table, vans) for vans in (3, 4))
    where = [min(open_sites, key=lambda s: trip_cost(s, r)) for r in plan]
    return total + sum(RENT[s] for s in open_sites), list(zip(where, plan))

def with_distances(open_sites):
    """the classical estimate: out and back to the nearest depot"""
    return sum(RENT[s] for s in open_sites) + PER_KM * sum(
        min(2 * road(SITES[s], XY[i]) for s in open_sites)
        for i in range(1, 9))
# [/main]

if __name__ == "__main__":
    for k in (1, 2, 3):
        for sites in combinations(SITES, k):
            total, plan = with_routes(sites)
            print(f"{'+'.join(sites):17s} estimate "
                  f"{with_distances(sites):4d}   true cost {total}")
            if total == min(with_routes(c)[0] for m in (1, 2, 3)
                            for c in combinations(SITES, m)):
                print("   best:", *(f"{s}{r}" for s, r in plan))
