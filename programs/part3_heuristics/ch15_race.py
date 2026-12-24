# [main]
from multiprocessing import Pool
from race import instance, length, check, Q
from ch12_savings import savings
from ch15_alns import alns, random_removal, string_removal
from ch15_alns import related_removal, worst_removal
from ch15_pool import alns_pool

BUDGETS = [0.5, 1, 2, 5]
CASES = {
    "full": {},
    "equal weights": {"adapt": False},
    "no regret": {"fix": [1]},
    "random removal only": {"destroy": [random_removal]},
    "string removal only": {"destroy": [string_removal]},
    "no string removal": {"destroy": [random_removal, worst_removal,
                                      related_removal]},
    "accept better only": {"hot": 1e-9, "cold": 1e-10}}

def one(job):
    kind, seed, arg, rep = job
    xy, q, D = instance(seed)
    R = savings(lambda i, j: D[i][j], q, Q)
    if kind == "case":
        plan = alns(D, q, Q, R, 2, rep, **CASES[arg])[0]
    elif kind == "alns":
        plan = alns(D, q, Q, R, arg, rep)[0]
    else:
        plan = alns_pool(D, q, Q, R, arg, rep)[0]
    check(q, plan)
    return length(D, plan)

if __name__ == "__main__":
    S = range(1, 11)
    jobs = [(kind, s, t, s) for kind in ("alns", "alns + pool")
            for t in BUDGETS for s in S]
    jobs += [("case", s, c, r) for c in CASES for s in S for r in (1, 2, 3)]
    with Pool(3) as pool:
        value = dict(zip(jobs, pool.map(one, jobs, 1)))
    print("seconds      " + "".join(f"{t:9g}" for t in BUDGETS))
    for kind in ("alns", "alns + pool"):
        print(f"{kind:13s}" + "".join(
            f"{sum(value[kind, s, t, s] for s in S) / 10:9.1f}"
            for t in BUDGETS))
    print("ablation, 2 seconds, 3 seeds per instance")
    for c in CASES:
        v = [sum(value["case", s, c, r] for r in (1, 2, 3)) / 3 for s in S]
        full = [sum(value["case", s, "full", r] for r in (1, 2, 3)) / 3
                for s in S]
        worse = sum(a > b + 0.05 for a, b in zip(v, full))
        print(f"  {c:21s}{sum(v) / 10:8.1f}   worse than full: {worse}")
