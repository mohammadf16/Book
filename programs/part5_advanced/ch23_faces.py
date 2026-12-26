"""Dimension and facets of the tour polytope, counted from all tours."""
from itertools import combinations, permutations
import numpy as np

# [main]
def tours(n):
    """every tour of n cities as a 0-1 vector over the edges"""
    edges = {e: k for k, e in enumerate(combinations(range(n), 2))}
    rows = set()
    for p in permutations(range(1, n)):
        stops = (0, *p, 0)
        row = [0] * len(edges)
        for a, b in zip(stops, stops[1:]):
            row[edges[min(a, b), max(a, b)]] = 1
        rows.add(tuple(row))
    return edges, np.array(sorted(rows))

def dimension(points):
    """number of affinely independent points minus one"""
    if len(points) < 2:
        return len(points) - 1
    return int(np.linalg.matrix_rank(points[1:] - points[0]))

def face(points, edges, weight, value):
    """tours that satisfy the inequality with equality"""
    w = np.array([weight(e) for e in edges])
    assert min(points @ w) == value            # valid and touched
    return points[points @ w == value]
# [/main]

def crossing(S):
    return lambda e: (e[0] in S) != (e[1] in S)

if __name__ == "__main__":
    for n in (4, 5, 6, 7):
        edges, P = tours(n)
        dim = dimension(P)
        print(f"n={n}: {len(edges)} edges, {len(P)} tours, dimension {dim}")
        x0 = face(P, edges, lambda e: e == (0, 1), 0)
        cut = face(P, edges, crossing({0, 1}), 2)
        print("   x01 >= 0       :", dimension(x0), "of", dim - 1)
        print("   subtour {0,1}  :", dimension(cut), "of", dim - 1)
        if n >= 6:
            three = face(P, edges, crossing({0, 1, 2}), 2)
            print("   subtour {0,1,2}:", dimension(three), "of", dim - 1)
            H, T = {0, 1, 2}, [{0, 3}, {1, 4}, {2, 5}]
            comb = lambda e: crossing(H)(e) + sum(crossing(t)(e) for t in T)
            print("   comb           :", dimension(face(P, edges, comb, 10)),
                  "of", dim - 1)
