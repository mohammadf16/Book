"""Two triangles: a point that no subtour cut removes, and a comb that does."""
from itertools import combinations
import numpy as np
from scipy.optimize import linprog

# [main]
CITIES = range(6)
LINKS = {(0, 3), (1, 4), (2, 5)}
def d(i, j):
    if (i, j) in LINKS:
        return 1
    return 2 if (i < 3) == (j < 3) else 4      # same triangle or not

E = list(combinations(CITIES, 2))
cost = [d(*e) for e in E]
degree = [[v in e for e in E] for v in CITIES]
def border(S):
    return np.array([(i in S) != (j in S) for i, j in E], int)

subtour = [border(S) for k in (2, 3) for S in combinations(CITIES, k)]
HANDLE, TEETH = {0, 1, 2}, [{0, 3}, {1, 4}, {2, 5}]
comb = border(HANDLE) + sum(border(t) for t in TEETH)

def solve(cuts, right):
    r = linprog(cost, -np.array(cuts), -np.array(right),
                degree, [2] * 6, bounds=(0, 1), method="highs-ds")
    used = {e: round(float(v), 3) for e, v in zip(E, r.x) if v > 1e-9}
    return r.fun, used, r.x

value, plan, x = solve(subtour, [2] * len(subtour))
print("all subtour cuts:", value)
for share in (1, 0.5):
    print("  share", share, [e for e, v in plan.items() if v == share])
print("comb: left side", round(float(comb @ x), 3), "must be at least 10")
value, plan, x = solve(subtour + [comb], [2] * len(subtour) + [10])
print("with the comb:", value, list(plan))
# [/main]
