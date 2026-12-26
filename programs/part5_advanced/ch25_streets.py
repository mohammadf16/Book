"""Waste collection: the customers are streets."""
from math import inf
from ch25_doors import best_trip, split

# [data]
ROW = [(0, 1), (1, 2), (3, 4), (4, 5), (6, 7), (7, 8)]    # 200 m
COLUMN = [(0, 3), (1, 4), (2, 5), (3, 6), (4, 7), (5, 8)]  # 100 m
STREETS = {**{s: 2 for s in ROW}, **{s: 1 for s in COLUMN}}
BINS = {(0, 1): 4, (0, 3): 4, (1, 4): 3, (3, 4): 3,        # tonnes
        (3, 6): 2, (4, 5): 5, (4, 7): 2, (5, 8): 3}
TRUCK = 10
# [/data]

# [scan]
def distances(edges, n):
    d = [[0 if i == j else inf for j in range(n)] for i in range(n)]
    for (i, j), km in edges.items():
        d[i][j] = d[j][i] = km
    for k in range(n):
        for i in range(n):
            for j in range(n):
                d[i][j] = min(d[i][j], d[i][k] + d[k][j])
    return d

RULES = {"far": lambda back, load: -back, "near": lambda back, load: back,
         "far, then near": lambda back, load:
             -back if load <= TRUCK / 2 else back}

def path_scanning(d, rule):
    left, km, plan = dict(BINS), 0, []
    while left:
        here, load, route = 0, 0, []
        while True:
            can = [(d[here][a], RULES[rule](d[b][0], load), a, b)
                   for (i, j) in left for a, b in ((i, j), (j, i))
                   if load + left[i, j] <= TRUCK]
            if not can:
                break
            gap, _, a, b = min(can)              # nearest street first
            street = (a, b) if (a, b) in left else (b, a)
            km += gap + STREETS[street]
            load += left.pop(street)
            route.append((a, b))
            here = b
        km += d[here][0]
        plan.append(route)
    return km, plan
# [/scan]

if __name__ == "__main__":
    d = distances(STREETS, 9)
    print("all streets", sum(STREETS.values()), " with bins",
          sum(STREETS[s] for s in BINS), " tonnes", sum(BINS.values()))
    for rule in RULES:
        km, plan = path_scanning(d, rule)
        print(f"path scanning, {rule}: {km}")
        for r in plan:
            print("   ", *(f"{a}-{b}" for a, b in r))
    streets = list(BINS)
    doors = [[(i, j, STREETS[i, j]), (j, i, STREETS[i, j])]
             for i, j in streets]
    cost, trip = best_trip(doors, d)
    print("one big truck (rural postman):", cost[max(cost)])
    km, plan = split(cost, list(BINS.values()), TRUCK)
    print("best with capacity:", km)
    for mask in plan:
        print("   ", *("{}-{}".format(*doors[c][k][:2])
                       for c, k in trip[mask]), "=", cost[mask])
