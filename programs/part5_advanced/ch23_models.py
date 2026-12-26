"""Bounds of four compact models of Sepidar, three vehicles, kilometres."""
import pulp
from sepidar import DEMAND as q, CAPACITY as Q, dist

N = range(9)
A = [(i, j) for i in N for j in N if i != j]

def bound(kind, binary=False):
    m = pulp.LpProblem("model", pulp.LpMinimize)
    x = pulp.LpVariable.dicts("x", A, 0, 1,
                              "Binary" if binary else "Continuous")
    m += pulp.lpSum(dist(*a) * x[a] for a in A)
    for v in N:
        k = 1 if v else 3
        m += pulp.lpSum(x[a] for a in A if a[0] == v) == k
        m += pulp.lpSum(x[a] for a in A if a[1] == v) == k
# [main]
    if kind in ("load", "lifted load"):
        u = [pulp.LpVariable(f"u{i}", q[i], Q) for i in N]
        for i, j in A:
            if i and j:
                back = (Q - q[i] - q[j]) * x[j, i] if kind != "load" else 0
                if q[i] + q[j] > Q:            # the pair never shares a van
                    m += x[i, j] == 0
                    continue
                m += u[i] - u[j] + Q * x[i, j] + back <= Q - q[j]
    if kind == "one flow":
        f = pulp.LpVariable.dicts("f", A, 0)
        for i, j in A:
            m += f[i, j] >= q[j] * x[i, j]
            m += f[i, j] <= (Q - q[i]) * x[i, j]
        for j in N[1:]:
            m += pulp.lpSum(f[i, j] - f[j, i] for i in N if i != j) == q[j]
    if kind[:3] == "two":                      # load + empty space = Q
        full = pulp.LpVariable.dicts("full", A, 0)
        free = pulp.LpVariable.dicts("free", A, 0)
        for i, j in A:
            m += full[i, j] + free[i, j] == Q * x[i, j]
            if kind == "two flows, tight":
                m += full[i, j] >= q[j] * x[i, j]
                m += free[i, j] >= q[i] * x[i, j]
        for j in N[1:]:
            into = [i for i in N if i != j]
            m += pulp.lpSum(full[i, j] - full[j, i] for i in into) == q[j]
            m += pulp.lpSum(free[j, i] - free[i, j] for i in into) == q[j]
# [/main]
    m.solve(pulp.PULP_CBC_CMD(msg=0))
    return pulp.value(m.objective)

if __name__ == "__main__":
    for kind in ("load", "lifted load", "one flow", "two flows",
                 "two flows, tight"):
        print(f"{kind:16s} {bound(kind):7.2f}")
    print(f"optimal          {bound('one flow', True):7.2f}")
