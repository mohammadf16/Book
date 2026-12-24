"""Column generation for the race: q-routes without immediate return."""
import time
import highspy
import numpy as np
from ch16_qroute import BEST, qroutes
from race import instance, Q

# [master]
class Master:
    """min cost of columns: row 0 asks for enough vehicles,
    row i covers customer i at least once"""
    def __init__(self, n, vehicles):
        self.lp = highspy.Highs()
        self.lp.silent()
        for i in range(n):
            need = vehicles if i == 0 else 1
            self.lp.addRow(need, highspy.kHighsInf, 0, [], [])
        self.routes = []

    def add(self, cost, route):
        nodes, count = np.unique([0] + route, return_counts=True)
        self.lp.addCol(cost, 0.0, highspy.kHighsInf, len(nodes),
                       nodes.astype(np.int32), count.astype(float))
        self.routes.append(route)

    def solve(self):
        self.lp.run()
        value = self.lp.getInfo().objective_function_value
        return value, np.array(self.lp.getSolution().row_dual)

# [pricing]
def walk(pred, q, load, j):
    """the route behind cell (load, j) of the table, last customer first"""
    route, k = [], 0
    while j > 0:
        route.append(int(j))
        i, rest = pred[k, load, j], load - q[j]
        k = int(i > 0 and pred[0, rest, i] == j)
        load, j = rest, i
    return route

def generate(D, q, start, log=None):
    master = Master(len(q), -(-q.sum() // Q))
    for route in start:
        master.add(length(D, route), route)
    while True:
        value, u = master.solve()
        cost, pred = qroutes(D, q, u, True)
        closed = cost[0] + D[:, 0] - u[0]      # reduced cost per load, end
        if log is not None:
            log.append((value, closed.min(), len(master.routes)))
        if closed.min() > -1e-6:
            return value, u, master
        for j in range(1, len(q)):             # best route for every end
            load = closed[:, j].argmin()
            if closed[load, j] < -1e-6:
                route = walk(pred, q, load, j)
                master.add(length(D, route), route)

def length(D, route):
    stops = [0] + route + [0]
    return sum(D[a, b] for a, b in zip(stops, stops[1:]))

# [integer]
def integer(master, D, n, seconds=20):
    """best plan that uses only the generated columns"""
    best = {}
    for route in master.routes:
        route = list(dict.fromkeys(route))     # drop repeated visits
        cost, key = length(D, route), frozenset(route)
        if key not in best or cost < best[key][0]:
            best[key] = cost, route
    mip = highspy.Highs()
    mip.silent()
    mip.setOptionValue("time_limit", float(seconds))
    for _ in range(1, n):
        mip.addRow(1.0, highspy.kHighsInf, 0, [], [])
    for k, (cost, route) in enumerate(best.values()):
        mip.addCol(cost, 0.0, 1.0, len(route),
                   np.array(sorted(route), np.int32) - 1,
                   np.ones(len(route)))
        mip.changeColIntegrality(k, highspy.HighsVarType.kInteger)
    mip.run()
    return mip.getInfo().objective_function_value

# [main]
if __name__ == "__main__":
    gaps, plans = [], []
    for s in range(1, 11):
        _, q, D = instance(s)
        q, D, log = np.array(q), np.array(D), []
        t = time.time()
        value, u, m = generate(D, q, [[i] for i in range(1, 61)], log)
        spent = time.time() - t
        plans.append(integer(m, D, len(q)))
        gaps.append(100 * (1 - value / BEST[s - 1]))
        print(f"{s:2d} best {BEST[s-1]:7.1f}  bound {value:7.1f}"
              f"  gap {gaps[-1]:4.1f}%  rounds {len(log):3d}"
              f"  columns {len(m.routes):5d}  {spent:4.1f} s"
              f"  plan {plans[-1]:7.1f}")
    print(f"mean gap {np.mean(gaps):.2f}%  mean plan {np.mean(plans):.1f}")
