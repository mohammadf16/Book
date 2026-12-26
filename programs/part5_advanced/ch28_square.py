"""Length without solving: the square-root law and the ring formula."""
import random
from math import hypot, sqrt
from statistics import mean
from pyvrp import Model
from pyvrp.stop import MaxIterations
from race import instance, length, Q, N

# [main]
def solve(xy, q=None, capacity=None, vans=1, rounds=300):
    """a very good plan by PyVRP; returns its length"""
    m = Model()
    place = [m.add_location(round(1000 * x), round(1000 * y))
             for x, y in xy]
    depot = m.add_depot(place[0])
    m.add_vehicle_type(vans, capacity=capacity or len(xy),
                       start_depot=depot, end_depot=depot)
    for i in range(1, len(xy)):
        m.add_client(place[i], delivery=q[i] if q else 1)
    for i, a in enumerate(xy):
        for j, b in enumerate(xy):
            if i != j:
                m.add_edge(place[i], place[j],
                           distance=round(1000 * hypot(a[0] - b[0],
                                                       a[1] - b[1])))
    result = m.solve(stop=MaxIterations(rounds), seed=1,
                     display=False)
    return result.cost() / 1000

def one_tour(n, area):
    """square-root law for one tour through n random points"""
    return 0.7124 * sqrt(n * area)

def many_tours(xy, vans, area):
    """Daganzo: line-haul to the districts plus a tour inside them"""
    out = [hypot(x - xy[0][0], y - xy[0][1]) for x, y in xy[1:]]
    return 2 * mean(out) * vans, 0.57 * sqrt(len(out) * area)
# [/main]

def random_points(n, seed, side=100):
    rng = random.Random(seed)
    return [(rng.random() * side, rng.random() * side) for _ in range(n)]

if __name__ == "__main__":
    print("one tour: points, length, formula, length / sqrt(n A)")
    for n in (20, 50, 100, 200):
        real = mean(solve(random_points(n, s)) for s in range(5))
        print(f"{n:6d} {real:8.0f} {one_tour(n, 1e4):8.0f}"
              f" {real / sqrt(n * 1e4):8.3f}")
    print("many tours: vans, line-haul + local = formula, length, error")
    errors = []
    for seed in range(1, 11):
        xy, q, D = instance(seed)
        vans = -(-sum(q) // Q)
        haul, local = many_tours(xy, vans, 1e4)
        real = solve(xy, q, Q, vans + 2, 2000)
        errors.append((haul + local) / real - 1)
        print(f"{vans:6d} {haul:6.0f} + {local:.0f} = {haul + local:.0f}"
              f" {real:8.0f} {100 * errors[-1]:6.1f} %")
    print(f"mean absolute error {100 * mean(map(abs, errors)):.1f} %")
