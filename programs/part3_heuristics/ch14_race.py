# [main]
from multiprocessing import Pool
from race import instance, length, check, Q
from ch12_savings import savings
from ch14_anneal import anneal
from ch14_tabu import tabu
from ch14_ils import iterated
from ch14_genetic import genetic

NAMES = ["annealing", "tabu", "iterated", "genetic"]
BUDGETS = [0.5, 1, 2, 5]                              # seconds

def one(seed):
    xy, q, D = instance(seed)
    R = savings(lambda i, j: D[i][j], q, Q)
    out = {}
    for t in BUDGETS:
        runs = [anneal(D, q, Q, R, t, seed), tabu(D, q, Q, R, t),
                iterated(D, q, Q, R, t, seed), genetic(D, q, Q, t, seed)]
        for name, (plan, steps) in zip(NAMES, runs):
            check(q, plan)
            out[name, t] = round(length(D, plan), 1), steps
    return out

if __name__ == "__main__":
    with Pool(3) as pool:
        rows = pool.map(one, range(1, 11), 1)
    print("seconds    " + "".join(f"{t:9g}" for t in BUDGETS))
    for name in NAMES:
        mean = [sum(r[name, t][0] for r in rows) / 10 for t in BUDGETS]
        print(f"{name:11s}" + "".join(f"{v:9.1f}" for v in mean))
    print("per instance,", BUDGETS[-1], "seconds")
    for name in NAMES:
        print(f"{name:10s}", *[f"{r[name, BUDGETS[-1]][0]:.0f}"
                              for r in rows])
    print("steps", {n: rows[0][n, BUDGETS[-1]][1] for n in NAMES})
