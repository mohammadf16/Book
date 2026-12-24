# [main]
from itertools import combinations
from scipy.optimize import linprog

value, weight, room = [26, 21, 15, 28, 12], [4, 4, 3, 8, 7], 15
n, A, b = 5, [weight], [room]
while True:
    r = linprog([-v for v in value], A_ub=A, b_ub=b, bounds=(0, 1))
    x = abs(r.x)
    print("bound", round(-r.fun, 3), "x", [round(float(v), 3) for v in x])
    covers = [s for k in range(2, n + 1) for s in combinations(range(n), k)
              if sum(weight[i] for i in s) > room]
    worst = max(covers, key=lambda s: sum(x[i] for i in s) - (len(s) - 1))
    if sum(x[i] for i in worst) <= len(worst) - 1 + 1e-6:
        break                              # no violated cover inequality
    print("cut on items", [i + 1 for i in worst], "<=", len(worst) - 1)
    A = A + [[1 if i in worst else 0 for i in range(n)]]
    b = b + [len(worst) - 1]
# [/main]
