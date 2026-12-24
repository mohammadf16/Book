# [moves]
def moves(D, q, Q, R, kinds):
    """yield (change, kind, new routes by index) for every feasible move"""
    F = [[0] + r + [0] for r in R]
    W = [sum(q[c] for c in r) for r in R]
    P = [[0] for _ in R]                    # load up to each position
    for p, r in zip(P, R):
        for c in r:
            p.append(p[-1] + q[c])
    for a, A in enumerate(F):
        for i in range(1, len(A) - 1):
            u, p, s = A[i], A[i - 1], A[i + 1]
            out = D[p][s] - D[p][u] - D[u][s]
            for b, B in enumerate(F):
                if "relocate" in kinds and (a == b or W[b] + q[u] <= Q):
                    for j in range(len(B) - 1):          # after B[j]
                        if a == b and j in (i - 1, i):
                            continue
                        x, y = B[j], B[j + 1]
                        yield (out + D[x][u] + D[u][y] - D[x][y],
                               "relocate", (a, i, b, j))
                if "swap" in kinds and a < b:        # between two routes
                    for j in range(1, len(B) - 1):
                        v, x, y = B[j], B[j - 1], B[j + 1]
                        if (W[a] - q[u] + q[v] <= Q
                                and W[b] - q[v] + q[u] <= Q):
                            yield (D[p][v] + D[v][s] - D[p][u] - D[u][s]
                                   + D[x][u] + D[u][y] - D[x][v] - D[v][y],
                                   "swap", (a, i, b, j))
        for b, B in enumerate(F):
            if "2-opt" in kinds and a == b:
                for i in range(len(A) - 2):
                    for j in range(i + 2, len(A) - 1):
                        yield (D[A[i]][A[j]] + D[A[i + 1]][A[j + 1]]
                               - D[A[i]][A[i + 1]] - D[A[j]][A[j + 1]],
                               "2-opt", (a, i, b, j))
            if "2-opt*" in kinds and a < b:
                for i in range(len(A) - 1):
                    for j in range(len(B) - 1):
                        if (P[a][i] + W[b] - P[b][j] <= Q
                                and P[b][j] + W[a] - P[a][i] <= Q):
                            yield (D[A[i]][B[j + 1]] + D[B[j]][A[i + 1]]
                                   - D[A[i]][A[i + 1]] - D[B[j]][B[j + 1]],
                                   "2-opt*", (a, i, b, j))
# [apply]
def apply(R, kind, where):
    a, i, b, j = where
    R = [r[:] for r in R]
    if kind == "relocate":
        u = R[a].pop(i - 1)
        R[b].insert(j - 1 if a == b and j > i else j, u)
    elif kind == "swap":
        R[a][i - 1], R[b][j - 1] = R[b][j - 1], R[a][i - 1]
    elif kind == "2-opt":
        R[a][i:j] = R[a][i:j][::-1]
    else:                                              # swap the tails
        R[a], R[b] = R[a][:i] + R[b][j:], R[b][:j] + R[a][i:]
    return [r for r in R if r]

ALL = ("relocate", "swap", "2-opt", "2-opt*")

def descend(D, q, Q, R, kinds=ALL, first=False, log=False):
    """local search: best (or first) improving move until none is left"""
    steps = 0
    while True:
        found = (m for m in moves(D, q, Q, R, kinds) if m[0] < -1e-9)
        move = next(found, None) if first else min(found, default=None)
        if move is None:
            return R, steps
        R, steps = apply(R, *move[1:]), steps + 1
        if log:
            print(f"{move[1]:9s}{move[0]:+4d}", R)
# [run]
if __name__ == "__main__":
    from sepidar import dist, DEMAND, CAPACITY, route_length
    D = [[dist(i, j) for j in range(9)] for i in range(9)]
    for R in ([[1, 8, 7], [2, 4], [5, 3, 6]],          # savings
              [[8, 5, 3, 1], [6], [2, 4], [7]]):       # sweep from 8
        print("start", R, sum(map(route_length, R)))
        for kinds in (("relocate",), ("swap",), ALL):
            print(kinds)
            S, _ = descend(D, DEMAND, CAPACITY, R, kinds, log=True)
            print("   local optimum", sum(map(route_length, S)))
