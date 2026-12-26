"""Inventory routing: when to deliver, how much and in which order."""
from itertools import combinations, permutations
import pulp

# [data]
DAYS = 6
SHOPS = {1: (6, 4), 2: (-4, 1), 3: (11, 4), 4: (-3, -5)}
USE = {1: 3, 2: 2, 3: 4, 4: 2}               # pallets sold per day
ROOM = {1: 9, 2: 8, 3: 12, 4: 8}             # storage space
START = {1: 6, 2: 4, 3: 8, 4: 2}             # stock on the first morning
HOLD = {1: 3, 2: 3, 3: 3, 4: 3}              # cost per pallet and night
TRUCK, KM = 14, 4
# [/data]

def tour(group):
    if not group:
        return 0
    def length(order):
        stops = [(0, 0)] + [SHOPS[i] for i in order] + [(0, 0)]
        return sum(abs(a - c) + abs(b - d)
                   for (a, b), (c, d) in zip(stops, stops[1:]))
    return min(map(length, permutations(group)))

# [model]
def var(name, low=0, up=None, cat="Continuous"):
    return pulp.LpVariable(name, low, up, cat)

def plan(policy="free", maker=None):
    """policy 'free': any quantity; 'full': always fill the store;
    'daily': visit everybody every day.
    maker = (set-up cost, output per day, holding cost, first stock)"""
    m = pulp.LpProblem("stock", pulp.LpMinimize)
    groups = [g for k in range(5) for g in combinations(SHOPS, k)]
    T = range(DAYS)
    go = {(g, t): var(f"g{k}_{t}", 0, 1, "Binary")
          for k, g in enumerate(groups) for t in T}
    q = {(i, t): var(f"q{i}_{t}", cat="Integer")
         for i in SHOPS for t in T}
    stock = {(i, t): var(f"s{i}_{t}")
             for i in SHOPS for t in T}
    cost = pulp.lpSum(KM * tour(g) * go[g, t] for g, t in go)
    cost += pulp.lpSum(HOLD[i] * stock[i, t] for i, t in stock)
    for t in T:
        m += pulp.lpSum(go[g, t] for g in groups) == 1
        m += pulp.lpSum(q[i, t] for i in SHOPS) <= TRUCK
        if policy == "daily":
            m += go[tuple(SHOPS), t] == 1
        for i in SHOPS:
            before = stock[i, t - 1] if t else START[i]
            visit = pulp.lpSum(go[g, t] for g in groups if i in g)
            m += q[i, t] <= ROOM[i] * visit
            m += before + q[i, t] <= ROOM[i]           # it must fit
            m += stock[i, t] == before + q[i, t] - USE[i]
            if policy == "full":
                m += q[i, t] >= ROOM[i] - before - ROOM[i] * (1 - visit)
    if maker:
        setup, output, hold, first = maker
        on = [var(f"on{t}", 0, 1, "Binary") for t in T]
        made = [var(f"made{t}") for t in T]
        left = [var(f"left{t}") for t in T]
        for t in T:
            m += made[t] <= output * on[t]
            m += left[t] == (left[t - 1] if t else first) + made[t] \
                - pulp.lpSum(q[i, t] for i in SHOPS)
        cost += pulp.lpSum(setup * on[t] + hold * left[t] for t in T)
    m += cost
    m.solve(pulp.PULP_CBC_CMD(msg=0))
    days = []
    for t in T:
        g = next(g for g in groups if go[g, t].value() > .5)
        days.append({i: round(q[i, t].value()) for i in g})
    runs = [round(p.value()) for p in made] if maker else None
    return round(m.objective.value()), days, runs
# [/model]

if __name__ == "__main__":
    for name, policy in (("everybody, every day", "daily"),
                         ("always full", "full"), ("any quantity", "free")):
        cost, days, _ = plan(policy)
        print(f"{name}: cost {cost}")
        for t, day in enumerate(days, 1) if policy != "daily" else ():
            print("   day", t, day if day else "-")
    cost, days, runs = plan("free", (120, 30, 1, 10))
    print("with production: cost", cost, " output per day", runs)
