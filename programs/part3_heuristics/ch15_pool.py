# [main]
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import csc_matrix
from ch14_anneal import cost
from ch15_alns import alns

def best_mix(n, pool, limit):
    """set partitioning over all routes seen by the heuristic"""
    routes = list(pool.values())
    rows = [c - 1 for _, r in routes for c in r]
    cols = [j for j, (_, r) in enumerate(routes) for _ in r]
    A = csc_matrix((np.ones(len(rows)), (rows, cols)), (n, len(routes)))
    out = milp([v for v, _ in routes], integrality=np.ones(len(routes)),
               constraints=LinearConstraint(A, 1, 1), bounds=Bounds(0, 1),
               options={"time_limit": limit})
    if out.x is None:
        return None
    return [routes[j][1] for j in np.flatnonzero(out.x > 0.5)]

def alns_pool(D, q, Q, plan, seconds, seed=0):
    """alternate: search, recombine the pool, search again from the mix"""
    pool, k = {frozenset(r): (cost(D, [r]), r) for r in plan}, 0
    for part in range(2):
        plan, steps, _ = alns(D, q, Q, plan, 0.4 * seconds, seed + part,
                              pool=pool)
        k += steps
        mix = best_mix(len(q) - 1, pool, 0.1 * seconds)
        if mix and cost(D, mix) < cost(D, plan) - 1e-9:
            plan = mix
    return plan, k
