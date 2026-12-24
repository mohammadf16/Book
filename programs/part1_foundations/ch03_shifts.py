# [main]
import pulp
need = [4, 8, 10, 7, 12, 4]                    # drivers per 4-hour period
m = pulp.LpProblem("shifts", pulp.LpMinimize)
x = [pulp.LpVariable(f"start{t}", 0, cat="Integer") for t in range(6)]
m += pulp.lpSum(x)
for t in range(6):
    m += x[t] + x[t - 1] >= need[t]            # x[-1] is the last shift
m.solve(pulp.PULP_CBC_CMD(msg=0))
print("drivers", pulp.value(m.objective), [int(v.value()) for v in x])
# [/main]
