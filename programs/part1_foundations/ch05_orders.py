# [main]
from ch05_knapsack import branch_and_bound

def first_fit(value, weight, capacity):
    load = gain = 0
    for v, w in zip(value, weight):
        if load + w <= capacity:
            load, gain = load + w, gain + v
    return gain

import random
rng = random.Random(1)
for n in (10, 20, 30, 40):
    items = [(rng.randint(10, 99), rng.randint(10, 60)) for _ in range(n)]
    items.sort(key=lambda t: -t[0] / t[1])
    value, weight = [t[0] for t in items], [t[1] for t in items]
    room = sum(weight) // 2
    best, nodes = branch_and_bound(value, weight, room)
    print(f"n={n}: greedy {first_fit(value, weight, room)}  "
          f"optimal {best[0]}  nodes {len(nodes)}  subsets {2 ** n}")
# [/main]
