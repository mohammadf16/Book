# [main]
ARCS = {(1, 2): (2, 6), (1, 3): (5, 2), (2, 4): (3, 7), (2, 3): (1, 3),
        (3, 4): (6, 2), (3, 5): (7, 6), (4, 5): (2, 3), (4, 6): (9, 2),
        (5, 6): (2, 4)}                    # arc: (cost, time)

def constrained(arcs, source, limit):
    """nodes are numbered so that every arc goes to a larger number"""
    out, labels = {}, {v: [] for a in arcs for v in a}
    for (i, j), (c, t) in arcs.items():
        assert i < j
        out.setdefault(i, []).append((j, c, t))
    labels[source] = [(0, 0, (source,))]
    for v in sorted(labels):               # all arcs into v are done
        for j, c, t in out.get(v, []):
            for cost, time, p in labels[v]:
                new = (cost + c, time + t, p + (j,))
                if new[1] > limit:
                    continue               # resource limit
                if any(a <= new[0] and b <= new[1]
                       for a, b, _ in labels[j]):
                    continue               # dominated
                labels[j] = [x for x in labels[j]
                             if not (new[0] <= x[0] and new[1] <= x[1])]
                labels[j].append(new)
    return labels

labels = constrained(ARCS, 1, 15)
for v in sorted(labels):
    print(v, sorted((c, t) for c, t, _ in labels[v]))
for limit in (5, 10, 12, 15, 20):
    found = constrained(ARCS, 1, limit)[6]
    print("limit", limit, min(found) if found else None)
