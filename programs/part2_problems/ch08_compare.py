# [main]
import random
from ch07_subtour import tsp
from ch08_heuristics import (matrix, length, nearest_neighbour, insertion,
                             two_opt, christofides)
from ch08_onetree import ascent

methods = {"nearest neighbour": nearest_neighbour,
           "nearest insertion": insertion,
           "farthest insertion": lambda d: insertion(d, far=True),
           "Christofides": lambda d: christofides(d)[0]}
total, bound, cases, n = {}, 0, 10, 40
for seed in range(cases):
    rng = random.Random(seed)
    P = [(rng.randint(0, 999), rng.randint(0, 999)) for _ in range(n)]
    d = matrix(P)
    best = tsp(n, lambda i, j: d[i][j], show=False)[0]
    bound += ascent(d, 60, 150, 0.97) / best / cases
    for name, method in methods.items():
        tour = method(d)
        a, b = total.get(name, (0, 0))
        total[name] = (a + length(d, tour) / best / cases,
                       b + length(d, two_opt(d, tour)) / best / cases)
for name, (a, b) in total.items():
    print(f"{name:18s} +{100 * a - 100:4.1f}%   "
          f"after 2-opt +{100 * b - 100:4.1f}%")
print(f"1-tree bound       -{100 - 100 * bound:4.1f}%")
