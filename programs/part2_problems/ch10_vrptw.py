# [data]
import math
import pulp
from sepidar import dist, SPEED, SERVICE, DEMAND, CAPACITY, READY, DUE

N, H = 9, DUE[0]                        # nodes, planning horizon

def travel(i, j):
    return round(dist(i, j) / SPEED)    # minutes
# [windows]
def tighten(e, l):
    """windows after the first and last possible visits"""
    e = [0] + [max(e[i], travel(0, i)) for i in range(1, N)]
    l = [H] + [min(l[i], H - SERVICE - travel(i, 0)) for i in range(1, N)]
    return e, l

def arcs(e, l):
    """keep arc i->j only if i then j can fit in time and load"""
    A = []
    for i in range(N):
        for j in range(N):
            if i == j:
                continue
            if i and j:
                early = e[i] + SERVICE + travel(i, j)
                if early > l[j] or DEMAND[i] + DEMAND[j] > CAPACITY:
                    continue
            A.append((i, j))
    return A
# [model]
def solve(e, l, A, K=None, relax=False, big=None, weight=(0, 1)):
    """weight = (cost per vehicle, cost per km); K = number of vehicles"""
    m = pulp.LpProblem("vrptw", pulp.LpMinimize)
    x = pulp.LpVariable.dicts("x", A, 0, 1,
                              "Continuous" if relax else "Binary")
    t = [pulp.LpVariable(f"t{i}", e[i], l[i]) for i in range(N)]
    u = [pulp.LpVariable(f"u{i}", DEMAND[i], CAPACITY) for i in range(N)]
    used = pulp.lpSum(x[a] for a in A if a[0] == 0)
    m += weight[0] * used \
        + weight[1] * pulp.lpSum(dist(*a) * x[a] for a in A)
    if K:
        m += used == K
    for v in range(1, N):
        m += pulp.lpSum(x[a] for a in A if a[0] == v) == 1
        m += pulp.lpSum(x[a] for a in A if a[1] == v) == 1
    for i, j in A:
        if i and j:
            step = SERVICE + travel(i, j)
            M = big or max(0, l[i] + step - e[j])
            m += t[j] >= t[i] + step - M * (1 - x[i, j])
            m += u[j] >= u[i] + DEMAND[j] - CAPACITY * (1 - x[i, j])
    m.solve(pulp.PULP_CBC_CMD(msg=0))
    if m.status != 1:
        return None
    if relax:
        return round(pulp.value(m.objective), 2)
    nxt = {a[0]: a[1] for a in A if a[0] and x[a].value() > 0.5}
    routes = []
    for a in A:
        if a[0] == 0 and x[a].value() > 0.5:
            r = [a[1]]
            while nxt[r[-1]]:
                r.append(nxt[r[-1]])
            routes.append(r)
    return round(pulp.value(m.objective), 2), routes
# [run]
if __name__ == "__main__":
    everything = [(i, j) for i in range(N) for j in range(N) if i != j]
    e, l = tighten(READY, DUE)
    A = arcs(e, l)
    print("earliest", e[1:])
    print("latest  ", l[1:])
    print("arcs", len(everything), "->", len(A))
    print("LP, all arcs, M=2000 :", solve(READY, DUE, everything, 3, True,
                                          2000))
    print("LP, kept arcs, M=2000:", solve(e, l, A, 3, True, 2000))
    print("LP, kept arcs, own M :", solve(e, l, A, 3, True))
    print("optimal              :", solve(e, l, A, 3))
    print("fewest vehicles first:", solve(e, l, A, None, False, None,
                                          (1000, 1)))
    for w in (0, 30, 60):
        e2 = [0] + [max(0, a - w) for a in READY[1:]]
        l2 = [H] + [b + w for b in DUE[1:]]
        e2, l2 = tighten(e2, l2)
        print("windows wider by", w, ":", solve(e2, l2, arcs(e2, l2), 3))
