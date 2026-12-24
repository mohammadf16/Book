# [main]
from itertools import permutations
import pulp
from sepidar import dist, DEMAND, CAPACITY, route_length

def assign(seeds):
    """Fisher-Jaikumar: price of joining a seed, then an assignment model"""
    N = range(1, 9)
    c = {(i, k): dist(0, i) + dist(i, k) - dist(0, k)
         for i in N for k in seeds}
    m = pulp.LpProblem("gap", pulp.LpMinimize)
    y = pulp.LpVariable.dicts("y", c, 0, 1, "Binary")
    m += pulp.lpSum(c[a] * y[a] for a in c)
    for i in N:
        m += pulp.lpSum(y[i, k] for k in seeds) == 1
    for k in seeds:
        m += y[k, k] == 1                          # a seed stays home
        m += pulp.lpSum(DEMAND[i] * y[i, k] for i in N) <= CAPACITY
    m.solve(pulp.PULP_CBC_CMD(msg=0))
    groups = [[i for i in N if y[i, k].value() > 0.5] for k in seeds]
    return pulp.value(m.objective), groups

for seeds in [(3, 4, 5), (4, 5, 6), (2, 5, 6), (1, 7, 8)]:
    value, groups = assign(seeds)
    tours = [min(permutations(g), key=route_length) for g in groups]
    print(seeds, "assignment", value, tours, sum(map(route_length, tours)))
