"""One van and one drone: exact dynamic programming over operations."""
from functools import lru_cache
from itertools import combinations
from math import hypot
from sepidar import XY, dist

N = range(1, 9)
INF = float("inf")

def subsets(s):
    items = [i for i in N if s >> i & 1]
    for k in range(len(items) + 1):
        for g in combinations(items, k):
            yield sum(1 << i for i in g)

@lru_cache(None)
def van(u, s, w):
    """shortest van path u -> w that visits exactly the set s on the way"""
    if s == 0:
        return dist(u, w)
    return min(van(u, s ^ (1 << i), i) + dist(i, w)
               for i in N if s >> i & 1)

# [solve]
def solve(speed, reach):
    """speed: drone speed / van speed; reach: longest flight (km)"""
    def fly(i, j):
        return hypot(XY[i][0] - XY[j][0], XY[i][1] - XY[j][1])

    @lru_cache(None)
    def step(u, s, w):
        """van and drone leave u together and meet again at w"""
        best = (van(u, s, w), 0)                 # 0: the drone stays on
        for i in N:
            if s >> i & 1 and fly(u, i) + fly(i, w) <= reach:
                t = max(van(u, s ^ (1 << i), w),
                        (fly(u, i) + fly(i, w)) / speed)
                best = min(best, (t, i))
        return best

    @lru_cache(None)
    def finish(u, left):
        """time to serve the set 'left' from u and be back at the depot"""
        best = (step(u, left, 0)[0], ((u, left, 0),))
        for s in subsets(left):
            for w in N:
                if left >> w & 1 and not s >> w & 1:
                    rest = left ^ s ^ (1 << w)
                    t, plan = finish(w, rest)
                    t += step(u, s, w)[0]
                    if t < best[0] - 1e-9:
                        best = (t, ((u, s, w),) + plan)
        return best
    t, plan = finish(0, sum(1 << i for i in N))
    return t, [(u, w, [i for i in N if s >> i & 1], step(u, s, w)[1])
               for u, s, w in plan]

# [main]
if __name__ == "__main__":
    print("van alone:", van(0, sum(1 << i for i in N), 0), "km")
    for speed, reach in ((1, 20), (2, 20), (2, 12), (2, 99)):
        t, plan = solve(speed, reach)
        print(f"speed x{speed}, reach {reach:2d}: {t:5.1f} km of van time")
        for u, w, s, i in plan:
            by_van = [k for k in s if k != i]
            print(f"    {u} -> {w}  van {by_van}  drone {i or '-'}")
