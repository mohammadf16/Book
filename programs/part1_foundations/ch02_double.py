# [main]
from ch02_mst import tree
from sepidar import XY, route_length

neighbours = {v: [] for v in range(len(XY))}
for i, j, _ in tree:
    neighbours[i].append(j)
    neighbours[j].append(i)

def preorder(v, seen):
    seen.append(v)
    for w in sorted(neighbours[v]):
        if w not in seen:
            preorder(w, seen)
    return seen

tour = preorder(0, [])
print("tour", tour, "length", route_length(tour[1:]))
print("guarantee: at most", 2 * sum(d for *_, d in tree))
# [/main]
