# [main]
import pulp
# two jobs, one unloading dock, soft deadlines
DUR, DUE, FINE = {"A": 40, "B": 25}, {"A": 50, "B": 30}, {"A": 2, "B": 3}
M = sum(DUR.values())

m = pulp.LpProblem("dock", pulp.LpMinimize)
s = pulp.LpVariable.dicts("start", DUR, 0)
late = pulp.LpVariable.dicts("late", DUR, 0)
ab = pulp.LpVariable("A_first", cat="Binary")
m += pulp.lpSum(FINE[j] * late[j] for j in DUR)
for j in DUR:
    m += late[j] >= s[j] + DUR[j] - DUE[j]
m += s["B"] >= s["A"] + DUR["A"] - M * (1 - ab)
m += s["A"] >= s["B"] + DUR["B"] - M * ab
m.solve(pulp.PULP_CBC_CMD(msg=0))
first = "A" if ab.value() else "B"
print("fine", pulp.value(m.objective), "first job", first)
print({j: (s[j].value(), s[j].value() + DUR[j]) for j in DUR})
# [/main]
