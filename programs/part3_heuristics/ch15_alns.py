# [destroy]
import random
import time
from math import exp
from ch14_anneal import cost

def drop(plan, gone):
    return [r for r in ([c for c in r if c not in gone] for r in plan) if r]

def random_removal(D, q, plan, k, rng):
    return set(rng.sample([c for r in plan for c in r], k))

def worst_removal(D, q, plan, k, rng):
    """customers whose removal saves most, with some randomness"""
    save = {c: D[a][c] + D[c][b] - D[a][b] for r in plan
            for a, c, b in zip([0] + r, r, r[1:] + [0])}
    order, gone = sorted(save, key=save.get, reverse=True), set()
    while len(gone) < k:
        gone.add(order.pop(int(rng.random() ** 3 * len(order))))
    return gone

def related_removal(D, q, plan, k, rng):
    """Shaw: near customers with similar demand leave together"""
    C = [c for r in plan for c in r]
    gone = {rng.choice(C)}
    while len(gone) < k:
        s = rng.choice(sorted(gone))
        near = sorted((c for c in C if c not in gone),
                      key=lambda c: D[s][c] + 0.5 * abs(q[s] - q[c]))
        gone.add(near[int(rng.random() ** 6 * len(near))])
    return gone

def string_removal(D, q, plan, k, rng):
    """cut a piece out of several neighbouring routes"""
    s, gone = rng.randrange(1, len(q)), set()
    where = {c: r for r in plan for c in r}
    for c in sorted(where, key=D[s].__getitem__):
        r = where[c]
        if len(gone) >= k:
            break
        if gone.isdisjoint(r):
            n = min(len(r), rng.randint(1, 8), k - len(gone))
            i = r.index(c)
            a = rng.randint(max(0, i - n + 1), min(i, len(r) - n))
            gone.update(r[a:a + n])
    return gone
# [repair]
def repair(D, q, Q, plan, gone, regret, rng, blink=0.02):
    """regret 1 = cheapest first; places are skipped with prob. blink"""
    plan = [r[:] for r in plan]
    load = [sum(q[c] for c in r) for r in plan]
    def place(c, m):
        if load[m] + q[c] > Q:
            return (1e9, m, 0)
        best = (1e9, m, 0)
        for i, (a, b) in enumerate(zip([0] + plan[m], plan[m] + [0])):
            v = D[a][c] + D[c][b] - D[a][b]
            if v < best[0] and rng.random() > blink:
                best = (v, m, i)
        return best
    table = {c: [place(c, m) for m in range(len(plan))] for c in gone}
    while table:
        top = None
        for c, row in table.items():
            v = sorted(row)[:max(regret, 1)]
            v += [(2 * D[0][c], len(plan), 0)] * (max(regret, 1) - len(v))
            v = sorted(v + [(2 * D[0][c], len(plan), 0)])     # new route
            urgent = sum(x[0] - v[0][0] for x in v[1:regret])
            key = (-min(urgent, 1e8), v[0][0], c)
            if top is None or key < top[0]:
                top = key, c, v[0]
        _, c, (_, m, i) = top
        if m == len(plan):
            plan.append([])
            load.append(0)
        plan[m].insert(i, c)
        load[m] += q[c]
        del table[c]
        for d, row in table.items():
            row[m:m + 1] = [place(d, m)]
    return plan
# [alns]
DESTROY = [random_removal, worst_removal, related_removal, string_removal]
REPAIR = [1, 2, 3]                                       # regret order

def alns(D, q, Q, plan, seconds, seed=0, destroy=DESTROY, fix=REPAIR,
         adapt=True, pool=None, hot=0.01, cold=0.001):
    rng = random.Random(seed)
    now = best = cost(D, plan)
    x, top = plan, plan
    W = [[1.0] * len(destroy), [1.0] * len(fix)]
    P = [[0, 0] for _ in destroy], [[0, 0] for _ in fix]   # score, uses
    T0, start, k, share = hot * now, time.perf_counter(), 0, 0.0
    while share < 1:
        k += 1
        pick = [rng.choices(range(len(w)), w)[0] for w in W]
        n = rng.randint(4, max(5, len(q) // 5))
        gone = destroy[pick[0]](D, q, x, n, rng)
        y = repair(D, q, Q, drop(x, gone), gone, fix[pick[1]], rng)
        new, score = cost(D, y), 0
        if pool is not None:
            for r in y:
                pool[frozenset(r)] = min(pool.get(frozenset(r), (1e9,)),
                                         (cost(D, [r]), r))
        T = T0 * (cold / hot) ** share
        if new < now - 1e-9 or rng.random() < exp(min(0, now - new) / T):
            score = 6 if new < now - 1e-9 else 1
            x, now = y, new
            if new < best - 1e-9:
                best, top, score = new, y, 15
        for p, i in zip(P, pick):
            p[i][0] += score
            p[i][1] += 1
        if adapt and k % 100 == 0:
            for w, p in zip(W, P):
                for i, (s, u) in enumerate(p):
                    if u:
                        w[i] = max(0.05, 0.8 * w[i] + 0.2 * s / u)
                    p[i][:] = 0, 0
        share = (time.perf_counter() - start) / seconds
    return top, k, W
