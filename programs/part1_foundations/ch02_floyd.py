# [main]
INF = float("inf")
road = {(1, 2): 3, (1, 3): 10, (2, 3): 4, (2, 4): 8, (3, 4): 2}
nodes = [1, 2, 3, 4]
d = {(i, j): 0 if i == j else road.get((i, j), road.get((j, i), INF))
     for i in nodes for j in nodes}
via = {}
for k in nodes:                                # allowed intermediate nodes
    for i in nodes:
        for j in nodes:
            if d[i, k] + d[k, j] < d[i, j]:
                d[i, j], via[i, j] = d[i, k] + d[k, j], k

def path(i, j):
    """the real streets behind a distance"""
    if (i, j) not in via:
        return [i, j]
    k = via[i, j]
    return path(i, k)[:-1] + path(k, j)

for i, j in [(1, 3), (1, 4), (2, 4)]:
    print(i, j, "distance", d[i, j], "path", path(i, j))
# [/main]
