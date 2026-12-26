# [main]
import heapq
from math import floor
from scipy.optimize import linprog

def solve_mip(c, A, b, eps=1e-6):
    """max c x,  A x <= b,  x >= 0 integer.  Best-bound branch and bound"""
    def relax(lo, hi):
        r = linprog([-v for v in c], A_ub=A, b_ub=b,
                    bounds=list(zip(lo, hi)))
        return (-r.fun, r.x) if r.status == 0 else (None, None)

    n, best, best_x, nodes = len(c), float("-inf"), None, 0
    z, x = relax([0] * n, [None] * n)
    if z is None:
        return best, best_x, nodes
    heap = [(-z, 0, [0] * n, [None] * n, x)]
    while heap:
        z, _, lo, hi, x = heapq.heappop(heap)
        z = -z
        if z <= best + eps:
            break                              # no open node can be better
        nodes += 1
        frac = [abs(v - round(v)) for v in x]
        shown = [round(float(v), 3) + 0.0 for v in x]
        print(f"node {nodes}: bound {z:.3f}  x = {shown}")
        if max(frac) < eps:
            best, best_x = z, [round(v) for v in x]
            continue
        k = next(i for i in range(n) if frac[i] >= eps)
        for side in (0, 1):                # x_k <= floor, x_k >= floor+1
            lo2, hi2 = lo[:], hi[:]
            if side == 0:
                hi2[k] = floor(x[k])
            else:
                lo2[k] = floor(x[k]) + 1
            z2, x2 = relax(lo2, hi2)
            if z2 is not None and z2 > best + eps:
                heapq.heappush(heap, (-z2, 2 * nodes + side, lo2, hi2, x2))
    return best, best_x, nodes

print(solve_mip([6, 5], [[4, 1], [2, 5]], [20, 16]))
# [/main]
