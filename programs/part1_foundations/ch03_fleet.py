# [main]
import pulp

ORDERS = {1: (3, 0), 2: (7, 0), 3: (4, 1), 4: (6, 0), 5: (2, 1),
          6: (5, 0), 7: (8, 0), 8: (3, 1), 9: (4, 0), 10: (6, 0)}
#        order: (pallets, 1 = needs refrigeration)
TYPES = {"van": (6, 90, 3, 0), "truck": (14, 160, 2, 0),
         "reefer": (12, 190, 1, 1)}
#        type: (capacity, daily cost, available, refrigerated)

vehicles = [(t, k) for t in TYPES for k in range(TYPES[t][2])]
m = pulp.LpProblem("fleet", pulp.LpMinimize)
y = pulp.LpVariable.dicts("use", vehicles, cat="Binary")
pairs = [(o, v) for o in ORDERS for v in vehicles]
x = pulp.LpVariable.dicts("load", pairs, cat="Binary")
m += pulp.lpSum(TYPES[v[0]][1] * y[v] for v in vehicles)
for o in ORDERS:
    m += pulp.lpSum(x[o, v] for v in vehicles) == 1
for v in vehicles:
    m += pulp.lpSum(ORDERS[o][0] * x[o, v] for o in ORDERS) \
        <= TYPES[v[0]][0] * y[v]
    for o in ORDERS:
        if ORDERS[o][1] > TYPES[v[0]][3]:
            m += x[o, v] == 0                  # cold order, warm vehicle
for t, k in vehicles:
    if k > 0:
        m += y[t, k] <= y[t, k - 1]            # symmetry breaking
m.solve(pulp.PULP_CBC_CMD(msg=0))
print(pulp.LpStatus[m.status], pulp.value(m.objective))
for v in vehicles:
    if y[v].value() > 0.5:
        load = [o for o in ORDERS if x[o, v].value() > 0.5]
        print(v, load, sum(ORDERS[o][0] for o in load), "/", TYPES[v[0]][0])
# [/main]
