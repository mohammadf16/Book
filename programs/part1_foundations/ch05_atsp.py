# [main]
from scipy.optimize import linear_sum_assignment

BAN = 999                          # larger than the length of any tour
COST = [[BAN, 6, 4, 15, 11], [14, BAN, 4, 8, 3], [4, 12, BAN, 5, 11],
        [4, 9, 10, BAN, 11], [4, 4, 12, 4, BAN]]

def relax(cost):
    """assignment relaxation: value and its shortest cycle"""
    rows, cols = linear_sum_assignment(cost)
    nxt = [int(j) for j in cols]
    cycles, seen = [], set()
    for i in range(len(nxt)):
        cyc = []
        while i not in seen:
            seen.add(i)
            cyc.append(i)
            i = nxt[i]
        if cyc:
            cycles.append(cyc)
    return sum(cost[i][nxt[i]] for i in range(len(nxt))), cycles

def solve(cost):
    best, best_tour, nodes = float("inf"), None, 0
    waiting = [(*relax(cost), cost)]                   # bound, cycles, node
    while waiting:
        item = min(waiting, key=lambda t: t[0])        # best bound first
        waiting.remove(item)
        value, cycles, node = item
        if value >= min(best, BAN):
            break
        nodes += 1
        print(f"node {nodes}: bound {value}",
              [[v + 1 for v in c] for c in cycles])
        if len(cycles) == 1:
            best, best_tour = value, cycles[0]
            continue
        short = min(cycles, key=len)
        for a, b in zip(short, short[1:] + short[:1]):
            child = [row[:] for row in node]
            child[a][b] = BAN                          # break this cycle
            waiting.append((*relax(child), child))
    return best, [v + 1 for v in best_tour], nodes

print(solve(COST))
# [/main]
