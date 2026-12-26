"""One tour for every day, although not everybody orders every day."""
from itertools import permutations, product
from sepidar import dist

# [main]
def expected(route, p, d=dist):
    """mean length when absent customers are skipped"""
    stops, total = (0,) + tuple(route) + (0,), 0
    here = [1] + [p[i] for i in route] + [1]
    for a in range(len(stops)):
        gone = here[a]          # a is there, those in between are not
        for b in range(a + 1, len(stops)):
            total += gone * here[b] * d(stops[a], stops[b])
            gone *= 1 - here[b]
            if gone == 0:
                break
    return total

def by_scenarios(route, p, d=dist):
    """the same number, day by day (2 ** n kinds of day)"""
    total = 0
    for day in product((0, 1), repeat=len(route)):
        chance, way = 1, [0]
        for i, there in zip(route, day):
            chance *= p[i] if there else 1 - p[i]
            if there:
                way.append(i)
        way.append(0)
        total += chance * sum(map(d, way, way[1:]))
    return total

# [/main]

SHOPS = [(0, 0), (5, 0), (-3, -6), (2, -3), (-4, -5), (5, -6)]

def road(i, j):
    return (abs(SHOPS[i][0] - SHOPS[j][0])
            + abs(SHOPS[i][1] - SHOPS[j][1]))

def km(route):
    way = (0,) + tuple(route) + (0,)
    return sum(map(road, way, way[1:]))

def reoptimised(p):
    """a new shortest tour every morning"""
    total = 0
    for day in product((0, 1), repeat=5):
        chance = 1
        for i, there in enumerate(day, 1):
            chance *= p[i] if there else 1 - p[i]
        who = [i for i, there in enumerate(day, 1) if there]
        total += chance * min(map(km, permutations(who)))
    return total

if __name__ == "__main__":
    for chance in (1, .8, .5, .2):
        p = {i: chance for i in range(1, 6)}
        orders = list(permutations(range(1, 6)))
        short = min(orders, key=lambda r: (km(r), expected(r, p, road)))
        smart = min(orders, key=lambda r: expected(r, p, road))
        print(f"each shop orders with chance {chance}")
        for text, r in (("shortest", short), ("a priori", smart)):
            print(f"  {text} {r} {km(r)} km, "
                  f"mean {expected(r, p, road):.2f}")
        print(f"  new tour every day: mean {reoptimised(p):.2f}")
        assert abs(expected(smart, p, road)
                   - by_scenarios(smart, p, road)) < 1e-9
