# [main]
from math import atan2, pi
from itertools import permutations

def by_angle(xy):
    x0, y0 = xy[0]
    angle = lambda i: atan2(xy[i][1] - y0, xy[i][0] - x0) % (2 * pi)
    return sorted(range(1, len(xy)), key=angle)

def sweep(order, q, Q):
    """fill vehicles in the given order"""
    routes, load = [[]], 0
    for c in order:
        if load + q[c] > Q:
            routes.append([])
            load = 0
        routes[-1].append(c)
        load += q[c]
    return routes

def petals(order, q, Q, cost):
    """best cut of the whole circle: try every first customer"""
    n, best = len(order), (float("inf"), None)
    for s in range(n):
        tour = order[s:] + order[:s]
        value, cut = [0] + [float("inf")] * n, [0] * (n + 1)
        for i in range(n):
            j, load = i + 1, q[tour[i]]
            while j <= n and load <= Q:
                v = value[i] + cost(tuple(tour[i:j]))
                if v < value[j]:
                    value[j], cut[j] = v, i
                load += q[tour[j]] if j < n else 0
                j += 1
        if value[n] < best[0]:
            plan, j = [], n
            while j:
                plan.append(tour[cut[j]:j])
                j = cut[j]
            best = (value[n], plan)
    return best
# [run]
if __name__ == "__main__":
    from sepidar import XY, DEMAND, CAPACITY, route_length

    def tsp(S):                                    # small sets only
        return min(route_length(p) for p in permutations(S))

    order = by_angle(XY)
    print("order", order)
    for s in range(8):
        plan = sweep(order[s:] + order[:s], DEMAND, CAPACITY)
        print("start", order[s], plan, len(plan), sum(map(tsp, plan)))
    print("petals", petals(order, DEMAND, CAPACITY, tsp))
