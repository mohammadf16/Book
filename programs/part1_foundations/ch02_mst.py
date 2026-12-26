# [main]
from sepidar import XY, dist

def kruskal(n, dist):
    edges = sorted((dist(i, j), i, j)
                   for i in range(n) for j in range(i + 1, n))
    parent = list(range(n))

    def root(v):                       # representative of v's component
        while parent[v] != v:
            parent[v] = parent[parent[v]]   # halve the path on the way
            v = parent[v]
        return v

    tree = []
    for d, i, j in edges:
        ri, rj = root(i), root(j)
        if ri != rj:                   # the edge joins two components
            parent[ri] = rj
            tree.append((i, j, d))
    return tree

tree = kruskal(len(XY), dist)
if __name__ == "__main__":
    print(*tree[:4], sep="  ")
    print(*tree[4:], sep="  ")
    print("total length:", sum(d for _, _, d in tree))
# [/main]
