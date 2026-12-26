"""Choices of place: lockers, delivery options, clusters."""
from math import inf
from itertools import permutations
from ch25_choose import shortest_tours
from ch25_doors import best_trip
from sepidar import XY, dist

# [cover]
def covering_tour(tour, radius):
    """visit some places so that everyone is within `radius` km"""
    def happy(mask):
        return all(any(mask >> j & 1 and dist(i, j) <= radius
                       for j in range(1, 9)) for i in range(1, 9))
    return min((tour[m], m) for m in tour if happy(m))
# [/cover]

# [options]
SITES = XY + [(2, 3), (4, -5)]                 # 9 and 10: two lockers
CHOICES = [[1, 9], [2, 9], [3], [4, 10], [5, 10], [6], [7, 10], [8, 10]]

def by_choice(choices):
    d = [[abs(a - c) + abs(b - e) for c, e in SITES] for a, b in SITES]
    cost, trip = best_trip([[(p, p, 0) for p in c] for c in choices], d)
    full = max(cost)
    return cost[full], [choices[c][k] for c, k in trip[full]]
# [/options]

# [cluster]
def clustered(groups):
    """finish one district before entering the next"""
    best = inf, None
    for order in permutations(groups):
        ends = {0: (0, ())}                    # last stop -> (km, way)
        for group in order:
            new = {}
            for way in permutations(group):
                inside = sum(map(dist, way, way[1:]))
                for last, (km, before) in ends.items():
                    v = km + dist(last, way[0]) + inside
                    if v < new.get(way[-1], (inf,))[0]:
                        new[way[-1]] = v, before + way
            ends = new
        best = min(best, min((km + dist(i, 0), way)
                             for i, (km, way) in ends.items()))
    return best
# [/cluster]

if __name__ == "__main__":
    tour = shortest_tours()
    for r in (0, 5, 7, 10, 12):
        km, m = covering_tour(tour, r)
        print(f"walk at most {r:2d} km: {km} km, stops",
              [i for i in range(9) if m >> i & 1])
    print("home only     :", *by_choice([[i] for i in range(1, 9)]))
    print("home or locker:", *by_choice(CHOICES))
    for groups in (((1, 3, 6), (2, 4), (5, 7, 8)),
                   ((1, 2), (3, 6), (4, 7), (5, 8))):
        print("clusters", groups, "->", *clustered(groups))
