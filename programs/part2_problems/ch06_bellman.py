# [main]
def bellman_ford(nodes, arcs, source):
    dist = {v: float("inf") for v in nodes}
    dist[source], prev = 0, {}
    for k in range(len(nodes)):
        changed = False
        for (i, j), c in arcs.items():
            if dist[i] + c < dist[j]:
                dist[j], prev[j], changed = dist[i] + c, i, True
        print("round", k + 1, dist)
        if not changed:
            return dist, prev
    raise ValueError("negative cycle")

ARCS = {(4, 5): 7, (3, 4): -6, (2, 3): 4, (1, 2): 5, (1, 3): 8,
        (2, 4): 3, (3, 5): 9}
print(bellman_ford(range(1, 6), ARCS, 1)[1])
ARCS[4, 2] = 1                             # an attractive return load
try:
    bellman_ford(range(1, 6), ARCS, 1)
except ValueError as e:
    print(e)
