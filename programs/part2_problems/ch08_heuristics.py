# [main]
def length(d, tour):
    return sum(d[a][b] for a, b in zip(tour, tour[1:] + tour[:1]))

def nearest_neighbour(d, start=0):
    tour, left = [start], set(range(len(d))) - {start}
    while left:
        tour.append(min(left, key=lambda j: (d[tour[-1]][j], j)))
        left.remove(tour[-1])
    return tour

def insertion(d, far=False, start=0):
    """nearest / farthest insertion at the cheapest position"""
    tour, left = [start], set(range(len(d))) - {start}
    pick = max if far else min
    while left:
        c = pick(sorted(left), key=lambda j: min(d[i][j] for i in tour))
        after = tour[1:] + tour[:1]
        k = min(range(len(tour)), key=lambda k: d[tour[k]][c]
                + d[c][after[k]] - d[tour[k]][after[k]])
        tour.insert(k + 1, c)
        left.remove(c)
    return tour

def two_opt(d, tour):
    """best improving exchange of two edges until none is left"""
    tour, n = tour[:], len(tour)
    while n > 3:
        gain, i, j = max((d[tour[i]][tour[i + 1]]
                          + d[tour[j]][tour[(j + 1) % n]]
                          - d[tour[i]][tour[j]]
                          - d[tour[i + 1]][tour[(j + 1) % n]], i, j)
                         for i in range(n - 2) for j in range(i + 2, n)
                         if (i, j) != (0, n - 1))   # skip adjacent edges
        if gain <= 1e-9:
            return tour
        tour[i + 1:j + 1] = reversed(tour[i + 1:j + 1])
    return tour
# [christofides]
import networkx as nx

def christofides(d):
    n = len(d)
    assert all(d[i][j] == d[j][i] for i in range(n) for j in range(i))
    G = nx.Graph()
    G.add_weighted_edges_from((i, j, d[i][j])
                              for i in range(n) for j in range(i))
    tree = nx.minimum_spanning_tree(G)
    odd = [v for v in tree if tree.degree(v) % 2]
    match = nx.min_weight_matching(G.subgraph(odd))
    H = nx.MultiGraph(tree)
    H.add_edges_from(match)
    tour = list(dict.fromkeys(v for v, _ in nx.eulerian_circuit(H, 0)))
    return tour, sorted(tree.edges), sorted(match)
# [data]
P = [(1, 0), (7, 4), (3, 0), (9, 6), (4, 4), (3, 5), (0, 6)]

def matrix(P):
    return [[abs(a - x) + abs(b - y) for x, y in P] for a, b in P]
# [run]
if __name__ == "__main__":
    d = matrix(P)
    for name, tour in [("nearest neighbour", nearest_neighbour(d)),
                       ("nearest insertion", insertion(d)),
                       ("farthest insertion", insertion(d, far=True)),
                       ("Christofides", christofides(d)[0])]:
        better = two_opt(d, tour)
        print(f"{name:18s} {tour} {length(d, tour)}",
              "  2-opt", length(d, better))
