"""Read a CVRPLIB instance, check a solution file, measure our methods."""
from math import hypot

# [read]
def read_vrp(file):
    """the fields used by the CVRP sets of CVRPLIB"""
    head, part, xy, q, depot = {}, None, {}, {}, []
    for line in open(file):
        word = line.split()
        if not word or word[0] == "EOF":
            continue
        if word[0].endswith("_SECTION"):
            part = word[0]
        elif part is None:
            key, _, value = line.partition(":")
            head[key.strip()] = value.strip().strip('"')
        elif part == "NODE_COORD_SECTION":
            xy[int(word[0])] = (float(word[1]), float(word[2]))
        elif part == "DEMAND_SECTION":
            q[int(word[0])] = int(word[1])
        elif part == "DEPOT_SECTION" and word[0] != "-1":
            depot.append(int(word[0]))
    if head["EDGE_WEIGHT_TYPE"] != "EUC_2D" or depot != [1]:
        raise ValueError("this reader knows only EUC_2D with depot 1")
    order = sorted(xy)                           # file 1..n -> book 0..n-1
    return ([xy[k] for k in order], [q[k] for k in order],
            int(head["CAPACITY"]), head)

def read_sol(file):
    plan, value = [], None
    for line in open(file):
        if line.startswith("Route"):
            plan.append([int(x) for x in line.split(":")[1].split()])
        elif line.startswith("Cost"):
            value = float(line.split()[1])
    return plan, value

def matrix(xy, whole=True):
    """TSPLIB rule: every distance is rounded to the nearest integer"""
    D = [[hypot(a - x, b - y) for x, y in xy] for a, b in xy]
    return [[int(v + 0.5) for v in r] for r in D] if whole else D

# [check]
def cost(D, plan):
    return sum(D[a][b] for r in plan for a, b in zip([0] + r, r + [0]))

def valid(plan, q, Q):
    return (sorted(c for r in plan for c in r) == list(range(1, len(q)))
            and all(sum(q[c] for c in r) <= Q for r in plan))

def gap(value, best):
    return 100 * (value - best) / best

# [run]
def ours(name, D, q, Q, seconds=20):
    from ch12_savings import savings
    from ch14_ils import iterated
    from ch15_alns import alns
    R = savings(lambda i, j: D[i][j], q, Q)
    if name == "savings":
        return R
    f = iterated if name == "iterated search" else alns
    return [r for r in f(D, q, Q, [list(r) for r in R], seconds, 1)[0] if r]

if __name__ == "__main__":
    xy, q, Q, head = read_vrp("data/X-n101-k25.vrp")
    plan, value = read_sol("data/X-n101-k25.sol")
    D = matrix(xy)
    print(head["NAME"], "customers", len(q) - 1, "capacity", Q,
          "load / capacity", round(sum(q) / Q, 2))
    print("solution file: valid", valid(plan, q, Q), "vans", len(plan),
          "stated", int(value), "computed", cost(D, plan))
    print("same routes without rounding:",
          round(cost(matrix(xy, False), plan), 1))
    for name in ("savings", "iterated search", "ALNS"):
        r = ours(name, D, q, Q)
        assert valid(r, q, Q)
        print(f"{name:16s}{cost(D, r):7d}  vans {len(r)}"
              f"  gap {gap(cost(D, r), value):.2f}%")
