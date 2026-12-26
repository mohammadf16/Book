"""Waiting customers, equal routes and the Pareto front."""
from itertools import permutations, product
from math import inf
from plans import best_orders, best_plan
from sepidar import dist, route_length

# [latency]
def waiting(route, d=dist):
    """sum of the arrival times (km driven before each customer)"""
    km, total, here = 0, 0, 0
    for j in route:
        km += d(here, j)
        total, here = total + km, j
    return total
# [/latency]

# [pareto]
def plans(table, vans, customers=range(1, 9)):
    """every split of the customers into `vans` groups"""
    if not customers or not vans:
        if not customers and not vans:
            yield []
        return
    for group in table:
        if customers[0] in group and group <= set(customers):
            rest = [i for i in customers if i not in group]
            for plan in plans(table, vans - 1, rest):
                yield [group] + plan

def front(points):
    """points that no other point beats in both numbers"""
    best, out = inf, []
    for p in sorted(set(points)):
        if p[1] < best:
            out.append(p)
            best = p[1]
    return out
# [/pareto]

if __name__ == "__main__":
    line = [0, 3, -4, 9]                       # a street: depot at 0
    on_line = lambda i, j: abs(line[i] - line[j])
    for order in permutations((1, 2, 3)):
        way = (0,) + order + (0,)
        print(order, "tour", sum(map(on_line, way, way[1:])),
              "waiting", waiting(order, on_line))
    short = best_plan(best_orders(route_length), 3)
    kind = best_plan(best_orders(waiting), 3)
    for name, (_, plan) in (("shortest", short), ("kindest ", kind)):
        print(name, sum(map(route_length, plan)), "km, waiting",
              sum(map(waiting, plan)), plan)
    table, points, spread = best_orders(route_length), [], []
    for plan in plans(table, 3):
        ways = [[(route_length(o), waiting(o)) for o in permutations(g)]
                for g in plan]
        for a, b, c in product(*map(set, ways)):
            points.append((a[0] + b[0] + c[0], a[1] + b[1] + c[1]))
            km = a[0], b[0], c[0]
            spread.append((sum(km), max(km) - min(km)))
    print("front (km, waiting):", front(points))
    print("front (km, longest - shortest):", front(spread))
    honest = [[table[g][0] for g in plan] for plan in plans(table, 3)]
    print("same, best orders only:",
          front([(sum(k), max(k) - min(k)) for k in honest]))
