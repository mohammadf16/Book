# [main]
def euler_circuit(edges, start):
    """Hierholzer: edges is a list of (u, v); every degree must be even"""
    adj = {}
    for k, (u, v) in enumerate(edges):
        adj.setdefault(u, []).append((v, k))
        adj.setdefault(v, []).append((u, k))
    odd = [v for v in adj if len(adj[v]) % 2]
    if odd:
        raise ValueError(f"odd vertices: {odd}")
    used, stack, circuit = set(), [start], []
    while stack:
        v = stack[-1]
        while adj[v] and adj[v][-1][1] in used:
            adj[v].pop()                       # skip streets already swept
        if adj[v]:
            w, k = adj[v].pop()
            used.add(k)
            stack.append(w)
        else:
            circuit.append(stack.pop())        # dead end: close the loop
    if len(circuit) != len(edges) + 1:
        raise ValueError("graph is not connected")
    return circuit[::-1]
# [/main]

# [run]
streets = {("A", "B"): 4, ("B", "C"): 3, ("A", "D"): 5, ("B", "E"): 2,
           ("C", "F"): 6, ("D", "E"): 3, ("E", "F"): 4, ("B", "D"): 6,
           ("A", "F"): 9}
print("street length", sum(streets.values()))
try:
    euler_circuit(list(streets), "A")
except ValueError as e:
    print(e)
tour = euler_circuit(list(streets) + [("A", "D"), ("E", "F")], "A")
print(tour)
# [/run]
