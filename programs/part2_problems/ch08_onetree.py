# [main]
import networkx as nx

def one_tree(d, price):
    """minimum 1-tree with node prices; returns bound and degrees"""
    n = len(d)
    w = lambda i, j: d[i][j] + price[i] + price[j]
    G = nx.Graph()
    G.add_weighted_edges_from((i, j, w(i, j))
                              for i in range(1, n) for j in range(1, i))
    edges = list(nx.minimum_spanning_tree(G).edges)
    near = sorted(range(1, n), key=lambda j: w(0, j))[:2]
    edges += [(0, j) for j in near]
    degree = [sum(v in e for e in edges) for v in range(n)]
    return sum(w(*e) for e in edges) - 2 * sum(price), degree

def ascent(d, step=1.0, rounds=60, shrink=0.95, show=0):
    price, best = [0.0] * len(d), float("-inf")
    for k in range(rounds):
        bound, degree = one_tree(d, price)
        best = max(best, bound)
        if k < show:
            print(k + 1, "bound", round(bound, 2), "degree", degree)
        if all(g == 2 for g in degree):
            break                          # the 1-tree is a tour: optimal
        price = [p + step * (g - 2) for p, g in zip(price, degree)]
        step *= shrink
    return best

if __name__ == "__main__":
    from ch08_heuristics import P, matrix
    print("bound", round(ascent(matrix(P), show=6), 2))
