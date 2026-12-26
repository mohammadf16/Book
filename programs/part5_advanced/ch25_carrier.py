"""Own vans or a carrier? Sepidar may hand customers over."""
from math import inf
from plans import best_orders, best_plan
from sepidar import DEMAND, FIXED, PER_KM, route_length

# [main]
def price(i):
    """the carrier asks a basic fee plus a price per pallet"""
    return 40 + 25 * DEMAND[i]

def cheapest(vans):
    """best split between own vans and the carrier"""
    table = best_orders(lambda r: FIXED + PER_KM * route_length(r))
    best = inf, None, None
    everyone = range(1, 9)
    for mask in range(1 << 8):
        own = [i for i in everyone if mask >> i - 1 & 1]
        given = [i for i in everyone if i not in own]
        cost, plan = best_plan(table, vans, own)
        best = min(best, (cost + sum(map(price, given)), plan, given),
                   key=lambda x: x[0])
    return best
# [/main]

if __name__ == "__main__":
    print("price of each customer:", [price(i) for i in range(1, 9)])
    for vans in range(4):
        print(vans, "own vans:", *cheapest(vans))
