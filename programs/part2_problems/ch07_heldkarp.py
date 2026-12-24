# [main]
from itertools import combinations

def held_karp(d):
    """d[i][j]: distance matrix; node 0 is home. Returns value and tour"""
    n = len(d)
    best = {(frozenset([j]), j): (d[0][j], 0) for j in range(1, n)}
    for size in range(2, n):
        for S in map(frozenset, combinations(range(1, n), size)):
            for j in S:
                best[S, j] = min((best[S - {j}, i][0] + d[i][j], i)
                                 for i in S if i != j)
    S = frozenset(range(1, n))
    value, j = min((best[S, j][0] + d[j][0], j) for j in S)
    tour = []
    while S:
        tour.append(j)
        S, j = S - {j}, best[S, j][1]
    return value, [0] + tour[::-1], best

if __name__ == "__main__":
    d = [[0, 6, 4, 15, 11], [14, 0, 4, 8, 3], [4, 12, 0, 5, 11],
         [4, 9, 10, 0, 11], [4, 4, 12, 4, 0]]
    value, tour, best = held_karp(d)
    for (S, j), (v, i) in best.items():
        if len(S) == 3:
            print(sorted(k + 1 for k in S), "last", j + 1, "value", v)
    print(value, [k + 1 for k in tour])
    from sepidar import dist
    value, tour, best = held_karp([[dist(i, j) for j in range(9)]
                                   for i in range(9)])
    print("Sepidar", value, tour, "states", len(best))
