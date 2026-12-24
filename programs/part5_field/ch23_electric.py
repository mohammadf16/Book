"""Electric vans for Sepidar: which routes survive a small battery?"""
import heapq
from itertools import combinations
import pulp
from sepidar import XY, DEMAND, CAPACITY

PLACE = dict(enumerate(XY)) | {"E": (7, -1), "W": (-3, -2)}  # two chargers

def d(a, b):
    (x, y), (s, t) = PLACE[a], PLACE[b]
    return abs(x - s) + abs(y - t)

# [route]
def route(group, battery):
    """shortest round trip that sees the group and never runs flat;
    label: (km, charges, km since the last charge, number, seen, path)"""
    count = 0                                    # breaks ties in the heap
    heap, kept = [(0, 0, 0, count, frozenset(), (0,))], {}
    while heap:
        km, stops, used, _, seen, path = heapq.heappop(heap)
        i = path[-1]
        if i == 0 and len(path) > 1:
            return km, path
        if any(a <= km and b <= stops and c <= used
               for a, b, c in kept.get((i, seen), [])):
            continue                             # dominated
        kept.setdefault((i, seen), []).append((km, stops, used))
        ahead = [j for j in group if j not in seen] or [0]
        for j in ahead + ["E", "W"]:
            now = used + d(i, j)
            if j == i or now > battery:
                continue  # the van would stop on the road
            count += 1
            power = j in ("E", "W")
            heapq.heappush(heap, (km + d(i, j), stops + power,
                                  0 if power else now,
                                  count, seen | ({j} & set(group)),
                                  path + (j,)))
    return None

# [choose]
def best_plan(battery):
    pool = {}
    for k in range(1, 6):
        for g in combinations(range(1, 9), k):
            if sum(DEMAND[i] for i in g) <= CAPACITY:
                r = route(g, battery)
                if r:
                    pool[g] = r
    if set(range(1, 9)) - {i for g in pool for i in g}:
        return None, len(pool)
    m = pulp.LpProblem()
    x = {g: pulp.LpVariable("x" + "_".join(map(str, g)), cat="Binary")
         for g in pool}
    m += pulp.lpSum(pool[g][0] * x[g] for g in pool)
    for i in range(1, 9):
        m += pulp.lpSum(x[g] for g in pool if i in g) == 1
    m.solve(pulp.PULP_CBC_CMD(msg=0))
    return [pool[g] for g in pool if x[g].value() > 0.5], len(pool)

if __name__ == "__main__":
    print("battery groups  km vans charges  plan")
    for battery in (22, 26, 30, 36, 42, 100):
        plan, n = best_plan(battery)
        if plan is None:
            print(f"{battery:7d} {n:6d}  some customer is out of reach")
            continue
        stops = sum(p in ("E", "W") for _, r in plan for p in r)
        km = sum(k for k, _ in plan)
        print(f"{battery:7d} {n:6d} {km:4d} {len(plan):4d}"
              f" {stops:7d}  ", " ".join("-".join(map(str, r[1:-1]))
                                         for _, r in plan))
