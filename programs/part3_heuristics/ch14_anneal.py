# [main]
import random
import time
from math import exp

def random_move(D, q, Q, R, rng):
    """(change, new versions of the touched routes) or None"""
    a, b = rng.randrange(len(R)), rng.randrange(len(R) + 1)
    A = R[a]
    B = R[b] if b < len(R) else []             # b = len(R): a new vehicle
    i, j = rng.randrange(len(A)), rng.randint(0, len(B))
    if a == b:
        i, j = sorted((i, rng.randrange(len(A))))
        if rng.random() < 0.5:
            new = [A[:i] + A[i:j + 1][::-1] + A[j + 1:]]      # 2-opt
        else:
            new = [A[:i] + A[i + 1:j + 1] + [A[i]] + A[j + 1:]]
    else:
        kind = rng.random()
        if kind < 0.4 or not B:
            new = [A[:i] + A[i + 1:], B[:j] + [A[i]] + B[j:]]
        elif kind < 0.7:
            j = min(j, len(B) - 1)
            new = [A[:i] + [B[j]] + A[i + 1:], B[:j] + [A[i]] + B[j + 1:]]
        else:
            new = [A[:i] + B[j:], B[:j] + A[i:]]              # tails
        if any(sum(q[c] for c in r) > Q for r in new):
            return None
    old = [A] if a == b else [A, B]
    return cost(D, new) - cost(D, old), a, b, new

def cost(D, plan):
    return sum(D[u][v] for r in plan if r
               for u, v in zip([0] + r, r + [0]))

def anneal(D, q, Q, R, seconds, seed=0, hot=0.02, cold=0.001):
    """temperatures as a share of the average customer cost of the start"""
    rng, R = random.Random(seed), [r[:] for r in R]
    now = best = cost(D, R)
    plan, unit = [r[:] for r in R], 10 * now / (len(q) - 1)
    start, share, k = time.perf_counter(), 0.0, 0
    while share < 1:
        T = unit * hot * (cold / hot) ** share
        for _ in range(200):
            k += 1
            move = random_move(D, q, Q, R, rng)
            if move is None:
                continue
            change, a, b, new = move
            if change <= 0 or rng.random() < exp(-change / T):
                R[a] = new[0]
                if len(new) == 2:
                    R[b:b + 1] = [new[1]]
                R = [r for r in R if r]
                now += change
                if now < best - 1e-9:
                    best, plan = now, [r[:] for r in R]
        share = (time.perf_counter() - start) / seconds
    return plan, k
