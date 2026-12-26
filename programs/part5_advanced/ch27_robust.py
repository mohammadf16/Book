"""How much safety do we buy? Loads that may be larger than planned."""
from itertools import product
from math import inf
from plans import best_orders, best_plan
from sepidar import DEMAND, CAPACITY, FIXED, PER_KM, route_length

EXTRA = [0, 1, 2, 1, 2, 1, 2, 1, 1]          # largest surprise, pallets

# [main]
def worst_load(group, gamma):
    """planned load plus the `gamma` largest surprises"""
    surprise = sorted((EXTRA[i] for i in group), reverse=True)
    return sum(DEMAND[i] for i in group) + sum(surprise[:gamma])

def robust(gamma):
    """cheapest plan that survives any `gamma` surprises per van"""
    table = best_orders(lambda r: FIXED + PER_KM * route_length(r),
                        fits=lambda g: worst_load(g, gamma) <= CAPACITY)
    return min(best_plan(table, vans) for vans in range(3, 9))

def overload(plan, low=.25, high=.25):
    """chance that some van is too full; each demand is lower, as
    planned or higher by EXTRA, independently"""
    fine = 1
    for route in plan:
        ok = 0
        for s in product((-1, 0, 1), repeat=len(route)):
            p = 1
            for k in s:
                p *= {-1: low, 0: 1 - low - high, 1: high}[k]
            load = sum(DEMAND[i] + k * EXTRA[i] for i, k in zip(route, s))
            ok += p * (load <= CAPACITY)
        fine *= ok
    return 1 - fine
# [/main]

if __name__ == "__main__":
    base = robust(0)[0]
    for gamma in range(4):
        cost, plan = robust(gamma)
        print(f"gamma {gamma}: {cost} (+{100 * (cost / base - 1):.0f} %)",
              f"{len(plan)} vans, overload {100 * overload(plan):.0f} %")
        print("   ", *plan)
