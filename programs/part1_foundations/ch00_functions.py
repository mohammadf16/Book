# [first]
def dist(a, b):
    """city-block distance of two points"""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def length(points):
    total = 0
    for a, b in zip(points, points[1:]):        # neighbours in the list
        total += dist(a, b)                     # total = total + ...
    return total

depot, one, three = (0, 0), (6, 4), (11, 4)
print(dist(depot, one), length([depot, one, three, depot]))
# [sort]
load = {1: 2, 2: 5, 3: 2, 4: 5, 6: 6}
print(sorted(load.values()))
print(sorted(load, key=lambda c: -load[c]))     # heaviest first
print(min(load, key=lambda c: (load[c], -c)))   # ties: larger number
print(any(v > 5 for v in load.values()), all(v > 0 for v in load.values()))
# [while]
from heapq import heappush, heappop

heap = []                        # always gives back the smallest item
for item in (7, 2, 9, 4):
    heappush(heap, item)
while heap:                      # as long as something is left
    print(heappop(heap), end=" ")
print()

best = float("inf")              # larger than every number
for value in (31, 27, 29):
    if value < best:
        best = value
assert best == 27                # stop with an error if this is false
print("smallest", best)
# [class]
from dataclasses import dataclass

@dataclass
class Label:                     # a small record with named fields
    cost: float
    load: int

a = Label(cost=-7, load=5)
print(a.cost, a.load, a)
