"""Two levels for Sepidar: trucks feed satellites, small vans deliver."""
from itertools import combinations, permutations
import pulp
from sepidar import XY, DEMAND, CAPACITY, dist, plan_cost

SAT = {"E": (8, -1), "W": (-2, -2)}
TRUCK, VAN = (20, 150, 4), (6, 40, 2)            # capacity, fixed, per km
HANDLING = 2                                     # per pallet at a satellite

def gap(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def tour(home, stops):
    return min(sum(gap(a, b) for a, b in zip((home,) + p, p + (home,)))
               for p in permutations(stops))

def solve(handling=HANDLING, room=None):
    m = pulp.LpProblem()
    cost, seen = [], {i: [] for i in range(1, 9)}
    need = {s: [] for s in SAT}                  # pallets leaving s
    for s in SAT:
        for k in range(1, 5):
            for g in combinations(range(1, 9), k):
                load = sum(DEMAND[i] for i in g)
                if load > VAN[0]:
                    continue
                y = pulp.LpVariable(f"v_{s}_" + "_".join(map(str, g)),
                                    cat="Binary")
                cost.append((VAN[1] + VAN[2] * tour(SAT[s],
                             [XY[i] for i in g]) + handling * load) * y)
                need[s].append(load * y)
                for i in g:
                    seen[i].append(y)
    fed = {s: [] for s in SAT}                   # pallets brought to s
    for name, stops in (("E", "E"), ("W", "W"), ("EW", "EW")):
        n = pulp.LpVariable("t_" + name, 0, 3, "Integer")
        cost.append((TRUCK[1] + TRUCK[2]
                     * tour((0, 0), [SAT[s] for s in stops])) * n)
        drop = {s: pulp.LpVariable(f"d_{name}_{s}", 0) for s in stops}
        m += pulp.lpSum(drop.values()) <= TRUCK[0] * n
        for s in stops:
            fed[s].append(drop[s])
    m += pulp.lpSum(cost)
    for i in seen:
        m += pulp.lpSum(seen[i]) == 1
    for s in SAT:
        m += pulp.lpSum(fed[s]) >= pulp.lpSum(need[s])
        if room:
            m += pulp.lpSum(need[s]) <= room
    m.solve(pulp.PULP_CBC_CMD(msg=0))
    used = [(v.name, round(v.value(), 1)) for v in m.variables()
            if v.value() and v.value() > 1e-6]
    return pulp.value(m.objective), used

if __name__ == "__main__":
    print("one level    :", plan_cost([[1, 3, 6], [2, 4], [7, 5, 8]]))
    for h in (0, 1, 2, 4):
        z, used = solve(h)
        print(f"two levels, handling {h}: {z:.0f}")
        print("", " ".join(f"{a}={b:g}" for a, b in used))
