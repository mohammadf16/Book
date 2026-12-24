# [main]
import pulp

OPEN = [30, 35, 25]                            # daily cost of each depot
COST = [[12, 18, 27, 42, 51, 60],              # depot i serves zone j
        [36, 24, 15, 15, 27, 39],
        [57, 51, 42, 27, 15, 12]]
I, J = range(3), range(6)

def solve(strong, relax):
    kind = "Continuous" if relax else "Binary"
    m = pulp.LpProblem("facility", pulp.LpMinimize)
    y = pulp.LpVariable.dicts("open", I, 0, 1, kind)
    x = pulp.LpVariable.dicts("serve", [(i, j) for i in I for j in J], 0, 1)
    m += (pulp.lpSum(OPEN[i] * y[i] for i in I)
          + pulp.lpSum(COST[i][j] * x[i, j] for i in I for j in J))
    for j in J:
        m += pulp.lpSum(x[i, j] for i in I) == 1
    for i in I:
        if strong:
            for j in J:
                m += x[i, j] <= y[i]
        else:
            m += pulp.lpSum(x[i, j] for j in J) <= len(J) * y[i]
    m.solve(pulp.PULP_CBC_CMD(msg=0))
    opened = [round(y[i].value(), 3) for i in I]
    return round(pulp.value(m.objective), 2), opened

print("integer      ", solve(True, False))
print("weak bound   ", solve(False, True))
print("strong bound ", solve(True, True))
# [/main]
