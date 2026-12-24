# [main]
from itertools import combinations

def savings(d, q, Q, lam=1.0, log=False):
    """parallel Clarke-Wright; d(i, j) = distance, node 0 = depot"""
    n = len(q)
    route = {i: [i] for i in range(1, n)}          # customer -> its route
    order = sorted(((d(0, i) + d(0, j) - lam * d(i, j), i, j)
                    for i, j in combinations(range(1, n), 2)),
                   key=lambda t: (-t[0], t[1], t[2]))
    for s, i, j in order:
        a, b = route[i], route[j]
        if s <= 0 or a is b:
            continue
        if sum(q[c] for c in a) + sum(q[c] for c in b) > Q:
            continue
        if i not in (a[0], a[-1]) or j not in (b[0], b[-1]):
            continue                               # not next to the depot
        if a[-1] != i:
            a = a[::-1]
        if b[0] != j:
            b = b[::-1]
        joined = a + b
        for c in joined:
            route[c] = joined
        if log:
            print(f"saving {s:g}  join {i}-{j}  ->", joined)
    plan = []
    for r in route.values():
        if r not in plan:
            plan.append(r)
    return plan
# [run]
if __name__ == "__main__":
    from sepidar import dist, DEMAND, CAPACITY, route_length, plan_cost
    plan = savings(dist, DEMAND, CAPACITY, log=True)
    print(plan, sum(map(route_length, plan)), "km", plan_cost(plan))
    for k in range(0, 21, 2):
        plan = savings(dist, DEMAND, CAPACITY, k / 10)
        print("shape", k / 10, plan, sum(map(route_length, plan)))
