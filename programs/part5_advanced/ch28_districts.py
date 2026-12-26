"""Fixed districts for the drivers or fresh routes every day?"""
import random
from math import atan2
from statistics import mean
from race import instance, Q
from ch28_square import solve

# [main]
def sectors(xy, weight, k):
    """cut the city into k slices with about the same expected load"""
    x0, y0 = xy[0]
    around = sorted(range(1, len(xy)),
                    key=lambda i: atan2(xy[i][1] - y0, xy[i][0] - x0))
    share, slices, load = sum(weight) / k, [[]], 0
    for i in around:
        if load + weight[i] / 2 > share * len(slices) and len(slices) < k:
            slices.append([])
        slices[-1].append(i)
        load += weight[i]
    return slices

def day_cost(xy, q, group):
    """best routes for the customers of one group who ordered today"""
    here = [i for i in group if q[i]]
    if not here:
        return 0, 0
    load = sum(q[i] for i in here)
    trips = -(-load // Q)
    km = solve([xy[0]] + [xy[i] for i in here],
               [0] + [q[i] for i in here], Q, trips + 1, 150)
    return km, trips
# [/main]

if __name__ == "__main__":
    xy, q, _ = instance(2)
    rng = random.Random(7)
    days = [[v if rng.random() < .6 else 0 for v in q] for _ in range(10)]
    everyone = range(1, len(xy))
    free = [day_cost(xy, d, everyone) for d in days]
    print(f"fresh routes : {mean(k for k, _ in free):6.0f} km a day, "
          f"{mean(t for _, t in free):.1f} trips")
    for k in (3, 4, 5, 6):
        zones = sectors(xy, q, k)
        fixed = [[day_cost(xy, d, z) for z in zones] for d in days]
        km = mean(sum(c for c, _ in day) for day in fixed)
        print(f"{k} districts  : {km:6.0f} km a day, "
              f"{mean(sum(t for _, t in day) for day in fixed):.1f} trips, "
              f"loads {[sum(q[i] for i in z) for z in zones]}")
