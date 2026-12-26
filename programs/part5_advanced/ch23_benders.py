"""Benders decomposition for the three sites of chapter 16, step by step."""
# [main]
import pulp

RENT = [9, 5, 9]
COST = [[9, 5, 3, 8, 7], [9, 9, 4, 3, 9], [2, 7, 7, 6, 4]]
SITES, AREAS = range(3), range(5)

def subproblem(is_open):
    """service cost for fixed sites, and one best dual price per area"""
    near = [sorted(COST[s][i] for s in is_open) for i in AREAS]
    price = [row[0] for row in near]
    saving = [sum(max(0, price[i] - COST[s][i]) for i in AREAS)
              for s in SITES]
    return sum(price), price, saving

def master(cuts):
    """eta >= sum of prices - saving of the opened sites"""
    m = pulp.LpProblem("master", pulp.LpMinimize)
    y = [pulp.LpVariable(f"y{s}", cat="Binary") for s in SITES]
    eta = pulp.LpVariable("eta", 0)
    m += pulp.lpSum(RENT[s] * y[s] for s in SITES) + eta
    m += pulp.lpSum(y) >= 1
    for total, saving in cuts:
        m += eta >= total - pulp.lpSum(saving[s] * y[s] for s in SITES)
    m.solve(pulp.PULP_CBC_CMD(msg=0))
    return pulp.value(m.objective), [s for s in SITES if y[s].value() > 0.5]

cuts, upper, lower = [], float("inf"), 0
is_open = [0]                                       # first try: site A
while True:
    service, price, saving = subproblem(is_open)
    total = service + sum(RENT[s] for s in is_open)
    upper = min(upper, total)
    names = "".join("ABC"[s] for s in is_open)
    print(f"open {names:3s} rent+service {total:3d}  upper {upper:3d}"
          f"  cut: eta >= {service} - {saving}")
    cuts.append((service, saving))
    lower, is_open = master(cuts)
    print(f"    master: lower bound {lower:g}")
    if lower >= upper - 1e-6:
        break
# [/main]
