# [data]
ROADS = {("S", "A"): 7, ("S", "B"): 3, ("A", "B"): 2, ("A", "C"): 7,
         ("B", "D"): 9, ("A", "D"): 5, ("C", "D"): 1, ("C", "E"): 4,
         ("D", "E"): 8, ("D", "H"): 11, ("E", "H"): 5}

def two_way(roads):
    adj = {}
    for (i, j), w in roads.items():
        adj.setdefault(i, {})[j] = w
        adj.setdefault(j, {})[i] = w
    return adj
# [main]
import heapq

def dijkstra(adj, source, target=None):
    dist, prev, done = {source: 0}, {}, {}     # done: fast lookup, in order
    heap = [(0, source)]
    while heap:
        d, v = heapq.heappop(heap)
        if v in done:
            continue                       # an older, longer label of v
        done[v] = d
        if v == target:
            break
        for w, length in adj[v].items():
            if d + length < dist.get(w, float("inf")):
                dist[w], prev[w] = d + length, v
                heapq.heappush(heap, (dist[w], w))
    return dist, prev, list(done)

def path(prev, v):
    route = [v]
    while v in prev:                       # walk back to the source
        v = prev[v]
        route.append(v)
    return route[::-1]

if __name__ == "__main__":
    dist, prev, done = dijkstra(two_way(ROADS), "S")
    for v in done:
        print(v, dist[v], "-".join(path(prev, v)))
