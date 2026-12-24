# [main]
from itertools import permutations
from time import perf_counter
from sepidar import route_length

def shortest_tour(customers):          # full enumeration, both directions
    return min(route_length(p) for p in permutations(customers))

for n in range(4, 9):
    t = perf_counter()
    best = shortest_tour(range(1, n + 1))
    print(n, "customers", "best tour", best,
          f"{1000 * (perf_counter() - t):8.1f} ms")
# [/main]
