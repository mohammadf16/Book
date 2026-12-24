# [main]
import pulp

supply = {"W1": 35, "W2": 35, "W3": 30}
demand = {"A": 20, "B": 30, "C": 25, "D": 25}
cost = {"W1": dict(A=4, B=7, C=9, D=6), "W2": dict(A=8, B=3, C=5, D=9),
        "W3": dict(A=6, B=8, C=4, D=3)}
m = pulp.LpProblem("transport", pulp.LpMinimize)
x = {(i, j): pulp.LpVariable(f"x_{i}{j}", 0)
     for i in supply for j in demand}
m += pulp.lpSum(cost[i][j] * x[i, j] for i, j in x)
for i in supply:
    m += pulp.lpSum(x[i, j] for j in demand) == supply[i], "s" + i
for j in demand:
    m += pulp.lpSum(x[i, j] for i in supply) == demand[j], "d" + j
m.solve(pulp.PULP_CBC_CMD(msg=0))
print("cost", pulp.value(m.objective))
for (i, j), var in x.items():
    if var.value():
        print(f"  {i}-{j}: {var.value():.0f}")
u = {i: m.constraints["s" + i].pi for i in supply}
v = {j: m.constraints["d" + j].pi for j in demand}
print("u", u)
print("v", v)
print("reduced", {i + j: round(cost[i][j] - u[i] - v[j])
                  for i, j in x if not x[i, j].value()})
# [/main]
