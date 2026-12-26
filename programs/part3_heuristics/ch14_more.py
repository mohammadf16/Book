"""Five more ideas on the same local search: variable neighbourhoods,
GRASP, guided local search, ants and path relinking."""
import random
import time
from ch12_savings import savings
from ch13_local import descend
from ch14_anneal import cost
from ch14_ils import split

# [vns]
def shake(D, q, Q, plan, k, rng):
    """move k random customers to random places, then cut again"""
    tour = [c for r in plan for c in r]
    for _ in range(k):
        c = tour.pop(rng.randrange(len(tour)))
        tour.insert(rng.randrange(len(tour) + 1), c)
    return split(D, q, Q, tour)

def vns(D, q, Q, R, seconds, seed=0, k_max=8):
    rng, k, steps = random.Random(seed), 1, 0
    best, stop = descend(D, q, Q, R)[0], time.perf_counter() + seconds
    while time.perf_counter() < stop:
        steps += 1
        new = descend(D, q, Q, shake(D, q, Q, best, k, rng), first=True)[0]
        if cost(D, new) < cost(D, best) - 1e-9:
            best, k = new, 1                     # success: small again
        else:
            k = k % k_max + 1                    # failure: a wider kick
    return best, steps
# [/vns]

# [grasp]
def careless(D, q, Q, alpha, rng):
    """insert customers one by one; choose among the nearly best moves"""
    plan, left = [], set(range(1, len(q)))
    load = []
    while left:
        moves = [(2 * D[0][c], c, len(plan), 0) for c in left]
        for a, r in enumerate(plan):
            way = [0] + r + [0]
            for c in left:
                if load[a] + q[c] <= Q:
                    moves.append(min(
                        (D[x][c] + D[c][y] - D[x][y], c, a, i)
                        for i, (x, y) in enumerate(zip(way, way[1:]))))
        low, high = min(moves)[0], max(moves)[0]
        short = [m for m in moves if m[0] <= low + alpha * (high - low)]
        _, c, a, i = rng.choice(short)
        if a == len(plan):
            plan.append([])
            load.append(0)
        plan[a].insert(i, c)
        load[a] += q[c]
        left.remove(c)
    return plan

def grasp(D, q, Q, R, seconds, seed=0, alpha=0.05):
    rng, steps, best = random.Random(seed), 0, R
    stop = time.perf_counter() + seconds
    while time.perf_counter() < stop:
        steps += 1
        new = descend(D, q, Q, careless(D, q, Q, alpha, rng), first=True)[0]
        best = min(best, new, key=lambda p: cost(D, p))
    return best, steps
# [/grasp]

# [guided]
def edges(plan):
    return [(min(a, b), max(a, b)) for r in plan
            for a, b in zip([0] + r, r + [0])]

def guided(D, q, Q, R, seconds, seed=0, weight=0.1):
    """long edges of a dead end get a penalty; search with fake lengths"""
    fake, times = [row[:] for row in D], {}
    now = best = descend(D, q, Q, R)[0]
    step = weight * cost(D, now) / len(edges(now))
    stop, steps = time.perf_counter() + seconds, 0
    while time.perf_counter() < stop:
        steps += 1
        a, b = max(edges(now),
                   key=lambda e: D[e[0]][e[1]] / (1 + times.get(e, 0)))
        times[a, b] = times.get((a, b), 0) + 1
        fake[a][b] = fake[b][a] = D[a][b] + step * times[a, b]
        now = descend(fake, q, Q, now, first=True)[0]
        if cost(D, now) < cost(D, best) - 1e-9:
            best = now
    return best, steps
# [/guided]

# [ants]
def ants(D, q, Q, R, seconds, seed=0, group=5, fade=0.9):
    rng, n = random.Random(seed), len(q)
    scent = [[1.0] * n for _ in range(n)]
    best = descend(D, q, Q, R)[0]
    stop, steps = time.perf_counter() + seconds, 0
    while time.perf_counter() < stop:
        plans = []
        for _ in range(group):
            left, tour, here = list(range(1, n)), [], 0
            while left:
                pull = [scent[here][c] * (1 / (1 + D[here][c])) ** 3
                        for c in left]
                here = rng.choices(left, pull)[0]
                left.remove(here)
                tour.append(here)
            plan = descend(D, q, Q, split(D, q, Q, tour), first=True)[0]
            plans.append(plan)
            steps += 1
        best = min(plans + [best], key=lambda p: cost(D, p))
        scent = [[max(.05, fade * s) for s in row] for row in scent]
        for a, b in edges(best):                 # the best plan smells
            scent[a][b] += 1
            scent[b][a] = scent[a][b]
    return best, steps
# [/ants]

# [relink]
def relink(D, q, Q, start, goal):
    """walk from one giant tour to another, one swap at a time;
    returns the best plan met on the way"""
    here, best = start[:], None
    for i, c in enumerate(goal):
        j = here.index(c)
        if i == j:
            continue
        here[i], here[j] = here[j], here[i]
        plan = split(D, q, Q, here)
        if best is None or cost(D, plan) < cost(D, best):
            best = plan
    return best
# [/relink]

METHODS = {"variable": vns, "grasp": grasp, "guided": guided, "ants": ants}

def one(job):
    from race import instance, length, check, Q
    name, seed, seconds = job
    xy, q, D = instance(seed)
    R = savings(lambda i, j: D[i][j], q, Q)
    plan, steps = METHODS[name](D, q, Q, R, seconds, seed)
    check(q, plan)
    return length(D, plan), steps

if __name__ == "__main__":
    from multiprocessing import Pool
    print("seconds          2        5   steps in 5 s")
    with Pool(4) as pool:
        for name in METHODS:
            row = []
            for seconds in (2, 5):
                runs = pool.map(one, [(name, s, seconds)
                                      for s in range(1, 11)], 1)
                row.append(sum(v for v, _ in runs) / 10)
            print(f"{name:10s}{row[0]:9.1f}{row[1]:9.1f}{runs[0][1]:9d}")
