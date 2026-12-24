# [main]
from itertools import combinations, permutations
from sepidar import DEMAND, CAPACITY, dist, route_length

ROUTES = {}                                    # best order of each group
for r in range(1, 9):
    for group in combinations(range(1, 9), r):
        if sum(DEMAND[i] for i in group) <= CAPACITY:
            ROUTES[group] = min(map(route_length, permutations(group)))

def ascent(vehicles, upper, steps):
    u = [0] + [2 * dist(0, i) * DEMAND[i] / CAPACITY for i in range(1, 9)]
    theta, best = 1.0, -1e9
    for k in range(1, steps + 1):
        s = min(ROUTES, key=lambda s: ROUTES[s] - sum(u[i] for i in s))
        value = sum(u) + vehicles * (ROUTES[s] - sum(u[i] for i in s))
        best = max(best, value)
        if k in (1, 2, 3, 5, 10, 20, 50, 100, 200, 400):
            print(f"{k:4d} {value:7.1f} {best:7.1f}  {s}")
        g = [0] + [1 - vehicles * (i in s) for i in range(1, 9)]
        step = theta * (upper - value) / sum(x * x for x in g)
        u = [a + step * b for a, b in zip(u, g)]
        if k % 30 == 0:
            theta *= 0.7
    return best

if __name__ == "__main__":
    PRICE = [0, 7, 7, 8, 13, 23, 27, 8, 7]
    slack = [c - sum(PRICE[i] for i in s) for s, c in ROUTES.items()]
    print(len(ROUTES), "groups, smallest reduced cost", min(slack),
          "bound", sum(PRICE))
    ascent(3, 110, 400)
