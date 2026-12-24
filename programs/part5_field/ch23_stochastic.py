"""Random demand for Sepidar: expected cost of a route, a better plan."""
import random
from itertools import combinations, permutations, product
import pulp
from sepidar import DEMAND, CAPACITY as Q, dist

ODDS = {i: [(DEMAND[i] + more, 1 / 3) for more in (-1, 0, 1)]
        for i in range(1, 9)}                    # one pallet less, equal, more

# [expected]
def expected(route):
    """fixed order; when the load runs out: depot, refill, come back"""
    total, state = dist(0, route[0]), {Q: 1.0}   # load on arrival: chance
    for k, i in enumerate(route):
        j = route[k + 1] if k + 1 < len(route) else 0
        after = {}
        for load, p in state.items():
            for need, chance in ODDS[i]:
                left, w = load - need, p * chance
                if left < 0:                     # short: refill and return
                    total += w * 2 * dist(i, 0)
                    left += Q
                if left == 0 and j:              # empty: refill on the way
                    total += w * (dist(i, 0) + dist(0, j))
                    left = Q
                else:
                    total += w * dist(i, j)
                after[left] = after.get(left, 0) + w
        state = after
    return total

def restock(route):
    """the driver may also refill early: best decision for every load"""
    n, value = len(route), {q: 0.0 for q in range(Q + 1)}
    for k in range(n - 1, -1, -1):
        i, j = route[k], route[k + 1] if k + 1 < n else 0
        go = {}
        for left in range(Q + 1):                # after serving i
            straight = dist(i, j) + value[left]
            detour = dist(i, 0) + dist(0, j) + value[Q]
            go[left] = min(straight, detour) if j else dist(i, 0)
        value = {q: sum(c * (go[q - need] if need <= q else
                             2 * dist(i, 0) + go[q - need + Q])
                        for need, c in ODDS[i]) for q in range(Q + 1)}
    return dist(0, route[0]) + value[Q]

# [choose]
def risk(group):
    """chance that the group does not fit in one van"""
    bad = 0
    for case in product(*(ODDS[i] for i in group)):
        p, load = 1.0, 0
        for need, c in case:
            p, load = p * c, load + need
        bad += p * (load > Q)
    return bad

def choose(cost, groups):
    m = pulp.LpProblem()
    x = {g: pulp.LpVariable("x" + "_".join(map(str, g)), cat="Binary")
         for g in groups}
    m += pulp.lpSum(cost[g][0] * x[g] for g in groups)
    for i in range(1, 9):
        m += pulp.lpSum(x[g] for g in groups if i in g) == 1
    m.solve(pulp.PULP_CBC_CMD(msg=0))
    return [cost[g][1] for g in groups if x[g].value() > 0.5]

def simulate(plan, days=200000, seed=1):
    rng, km = random.Random(seed), 0
    for _ in range(days):
        for r in plan:
            load, at = Q, 0
            for k, i in enumerate(r):
                km += dist(at, i)
                load, at = load - rng.choice(ODDS[i])[0], i
                if load < 0:
                    km, load = km + 2 * dist(i, 0), load + Q
                if load == 0 and k + 1 < len(r):
                    km, load, at = km + dist(i, 0), Q, 0
            km += dist(at, 0)
    return km / days

if __name__ == "__main__":
    groups = [g for k in range(1, 6) for g in combinations(range(1, 9), k)
              if sum(DEMAND[i] for i in g) <= Q + 2]
    def table(f, chosen):
        return {g: min((f(p), p) for p in permutations(g)) for g in chosen}
    fits = [g for g in groups if sum(DEMAND[i] for i in g) <= Q]
    def km(p):
        return sum(dist(a, b) for a, b in zip((0,) + p, p + (0,)))
    plain = choose(table(km, fits), fits)
    for title, plan in (
            ("average demand", plain),
            ("same groups, best order", [min(permutations(r), key=expected)
                                         for r in plain]),
            ("expected cost", choose(table(expected, groups), groups)),
            ("early refill allowed", choose(table(restock, groups),
                                            groups))):
        print(f"{title}: {plan}\n   planned {sum(map(km, plan))}"
              f"  expected {sum(map(expected, plan)):.2f}"
              f"  with early refill {sum(map(restock, plan)):.2f}")
    print("simulated:", round(simulate(plain), 2),
          round(simulate(choose(table(expected, groups), groups)), 2))
    for alpha in (0.4, 0.2, 0.1, 0.0):
        safe = [g for g in groups if risk(g) <= alpha + 1e-9]
        plan = choose(table(km, safe), safe)
        print(f"risk <= {alpha:.1f}: {len(plan)} vans,"
              f" {sum(map(km, plan))} km,"
              f" expected {sum(map(expected, plan)):.2f}\n   {plan}")
