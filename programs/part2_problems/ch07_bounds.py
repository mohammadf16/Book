# [main]
import pulp
import networkx as nx

def relaxation(n, d, kind):
    A = [(i, j) for i in range(n) for j in range(n) if i != j]
    m = pulp.LpProblem("bound", pulp.LpMinimize)
    x = pulp.LpVariable.dicts("x", A, 0, 1)
    m += pulp.lpSum(d(i, j) * x[i, j] for i, j in A)
    for v in range(n):
        m += pulp.lpSum(x[a] for a in A if a[0] == v) == 1
        m += pulp.lpSum(x[a] for a in A if a[1] == v) == 1
    if kind == "MTZ":
        u = pulp.LpVariable.dicts("u", range(1, n), 1, n - 1)
        for i, j in A:
            if i and j:
                m += u[i] - u[j] + (n - 1) * x[i, j] <= n - 2
    cuts = 0
    while True:
        m.solve(pulp.PULP_CBC_CMD(msg=0))
        if kind != "subtour":
            break
        G = nx.Graph()
        G.add_nodes_from(range(n))
        for i, j in A:
            if x[i, j].value() > 1e-6:
                old = G.get_edge_data(i, j, {"weight": 0})["weight"]
                G.add_edge(i, j, weight=old + x[i, j].value())
        if nx.is_connected(G):
            size, (S, _) = nx.stoer_wagner(G)       # minimum cut
        else:
            size, S = 0, next(iter(nx.connected_components(G)))
        if size > 2 - 1e-6:
            break
        m += pulp.lpSum(x[i, j] for i, j in A
                        if i in S and j not in S) >= 1
        cuts += 1
    return round(pulp.value(m.objective), 2), cuts

if __name__ == "__main__":
    import random
    from sepidar import dist
    from ch07_subtour import tsp, metric
    cases = [("Sepidar", 9, dist)]
    for seed in (10, 17, 29):
        r = random.Random(seed)
        P = [(r.randint(0, 99), r.randint(0, 99)) for _ in range(20)]
        cases.append((f"random {seed}", 20, metric(P)))
    for name, n, d in cases:
        print(f"{name:9s}", *(f"{k} {relaxation(n, d, k)[0]:7.2f} "
                              for k in ("assignment", "MTZ", "subtour")),
              "best", tsp(n, d, False)[0])
