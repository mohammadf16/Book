"""Data of the projects in chapter 25: the same for every reader."""
import random

def points(n, seed, half=20):
    """depot at the centre and n different points on a kilometre grid"""
    rng = random.Random(seed)
    P = [(0, 0)]
    while len(P) <= n:
        p = rng.randint(-half, half), rng.randint(-half, half)
        if p not in P:
            P.append(p)
    return P, rng

def dist(P, i, j):                         # city-block kilometres
    return abs(P[i][0] - P[j][0]) + abs(P[i][1] - P[j][1])

def library():
    """project 2: 14 villages, 2 min per km, 15 min per stop, 300 min"""
    P, rng = points(14, 232)
    return P, [0] + [rng.randint(10, 50) for _ in range(14)]

def drone():
    """project 3: 14 parcels; van 2 min and drone 1 min per km"""
    return points(14, 233)[0]

def clinic():
    """project 4: 12 visits, capacity 10, 1 min per km, 10 min each"""
    P, rng = points(12, 234)
    q = [0] + [rng.randint(1, 4) for _ in range(12)]
    ready = [0] + [30 * rng.randint(1, 6) for _ in range(12)]
    due = [480] + [a + rng.choice([30, 60, 90]) for a in ready[1:]]
    return P, q, ready, due

# [main]
if __name__ == "__main__":
    P, value = library()
    print("library:", P[1:4], value[1:4], "total value", sum(value))
    P = drone()
    print("drone:  ", P[1:4], "farthest", max(dist(P, 0, i)
                                              for i in range(1, 15)))
    P, q, ready, due = clinic()
    print("clinic: ", P[1:4], q[1:4], "total load", sum(q))
    print("windows:", list(zip(ready[1:4], due[1:4])))
