"""Exact answers for small problems: try every group and every order."""
from itertools import combinations, permutations
from math import inf
from sepidar import DEMAND, CAPACITY

# [main]
def fits(group):
    return sum(DEMAND[i] for i in group) <= CAPACITY

def best_orders(cost, customers=range(1, 9), fits=fits):
    """for every group that fits: (cost, order) of its best route"""
    table = {}
    for size in range(1, len(customers) + 1):
        for group in combinations(customers, size):
            if fits(group):
                order = min(permutations(group), key=cost)
                if cost(order) < inf:
                    table[frozenset(group)] = cost(order), order
    return table

def best_plan(table, vans, customers=range(1, 9), join=sum):
    """cheapest split of the customers into exactly `vans` groups"""
    if not customers or not vans:
        return (inf if customers or vans else 0), []
    best, left = (inf, []), set(customers)
    for group, (c, order) in table.items():
        if customers[0] in group and group <= left:
            rest = [i for i in customers if i not in group]
            c2, plan = best_plan(table, vans - 1, rest, join)
            best = min(best, (join([c, c2]), [order] + plan))
    return best
# [/main]

if __name__ == "__main__":
    from sepidar import route_length
    table = best_orders(route_length)
    print(len(table), "groups fit in one van")
    for vans in (3, 4, 5):
        print(vans, "vans:", *best_plan(table, vans))
