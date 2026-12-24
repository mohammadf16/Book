"""Nine stops in the old town of Shiraz, with street distances.
Map data (c) OpenStreetMap contributors, licence ODbL."""
import heapq
import json
from ch24_extract import metres

STOPS = [("Valiasr Park (start)", 29.60697, 52.55563, 0),
         ("Pars Museum", 29.61595, 52.54502, 3),
         ("Vakil Bath", 29.61440, 52.54493, 2),
         ("Vakil Cistern", 29.61716, 52.54680, 2),
         ("Naranjestan Garden", 29.60834, 52.55267, 4),
         ("Manteghinejad House", 29.61090, 52.54061, 2),
         ("Ordou Bazaar", 29.61164, 52.54609, 3),
         ("Afsharian Caravanserai", 29.60751, 52.55130, 3),
         ("Totonchi House", 29.61572, 52.55068, 2),
         ("Mohtasham House", 29.61849, 52.54620, 3)]
CAPACITY = 8                                     # boxes on a cargo tricycle

# [streets]
def load(file="data/shiraz.json"):
    g = json.load(open(file))
    out = [[] for _ in g["nodes"]]
    for a, b, m in g["arcs"]:
        out[a].append((b, m))
    return g["nodes"], out

def snap(nodes, p):
    """nearest street node, and how far it is"""
    return min((metres(p, x), k) for k, x in enumerate(nodes))

def dijkstra(out, s):
    dist, last, heap = {s: 0.0}, {}, [(0.0, s)]
    while heap:
        d, i = heapq.heappop(heap)
        if d > dist[i]:
            continue
        for j, m in out[i]:
            if d + m < dist.get(j, 1e18):
                dist[j], last[j] = d + m, i
                heapq.heappush(heap, (d + m, j))
    return dist, last

def matrices():
    nodes, out = load()
    at = [snap(nodes, s[1:3])[1] for s in STOPS]
    road = []
    for a in at:
        d = dijkstra(out, a)[0]
        road.append([round(d[b]) for b in at])
    line = [[round(metres(nodes[a], nodes[b])) for b in at] for a in at]
    return road, line

# [main]
def best(D):
    """exact answer: all groups that fit, best order, then the choice"""
    from itertools import combinations, permutations
    import pulp
    q = [s[3] for s in STOPS]
    pool = {}
    for k in range(1, 5):
        for g in combinations(range(1, len(q)), k):
            if sum(q[i] for i in g) <= CAPACITY:
                pool[g] = min((cost(D, [p]), p) for p in permutations(g))
    m = pulp.LpProblem()
    x = {g: pulp.LpVariable("x" + "_".join(map(str, g)), cat="Binary")
         for g in pool}
    m += pulp.lpSum(pool[g][0] * x[g] for g in pool)
    for i in range(1, len(q)):
        m += pulp.lpSum(x[g] for g in pool if i in g) == 1
    m.solve(pulp.PULP_CBC_CMD(msg=0))
    return [pool[g][1] for g in pool if x[g].value() > 0.5]

def cost(D, plan):
    return sum(D[a][b] for r in plan for a, b in zip((0,) + r, r + (0,)))

if __name__ == "__main__":
    road, line = matrices()
    n = range(len(STOPS))
    pairs = [(i, j) for i in n for j in n if i != j]
    print("street distances in metres")
    for i in n:
        print(f"{i:2d} {STOPS[i][0]:23s}",
              " ".join(f"{road[i][j]:4d}" for j in n))
    ratio = sorted(road[i][j] / line[i][j] for i, j in pairs)
    print(f"street / straight: median {ratio[len(ratio) // 2]:.2f}"
          f"  smallest {ratio[0]:.2f}  largest {ratio[-1]:.2f}")
    worst = max(pairs, key=lambda p: road[p[0]][p[1]] - road[p[1]][p[0]])
    i, j = worst
    print(f"one-way effect: {i} to {j} {road[i][j]} m, back {road[j][i]} m;"
          f" same both ways:"
          f" {sum(road[i][j] == road[j][i] for i, j in pairs)}"
          f" of {len(pairs)} pairs")
    a, b = best(line), best(road)
    print("plan from straight lines:", a)
    print("   looks", cost(line, a), "m, drives", cost(road, a), "m")
    print("plan from streets:", b)
    print("   drives", cost(road, b), "m")
