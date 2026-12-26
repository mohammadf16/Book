# [routes]
from itertools import combinations, permutations
from sepidar import DEMAND, CAPACITY, FIXED, PER_KM, route_length

def feasible_routes():
    """best stop order for every customer set that fits in a vehicle"""
    routes, customers = {}, range(1, len(DEMAND))
    for k in customers:
        fits = [s for s in combinations(customers, k)
                if sum(DEMAND[c] for c in s) <= CAPACITY]
        if not fits:
            break                      # larger sets cannot fit either
        for s in fits:
            routes[s] = min(permutations(s), key=route_length)
    return routes
# [/routes]

# [model]
import pulp

def solve(cost, relax=False):
    routes = feasible_routes()
    model = pulp.LpProblem("set_partitioning", pulp.LpMinimize)
    kind = "Continuous" if relax else "Binary"
    x = {s: pulp.LpVariable("x_" + "_".join(map(str, s)), 0, None, kind)
         for s in routes}
    model += pulp.lpSum(cost(routes[s]) * x[s] for s in routes)
    for c in range(1, 9):
        visits = pulp.lpSum(x[s] for s in routes if c in s)
        model += visits == 1, f"visit{c}"
    model.solve(pulp.PULP_CBC_CMD(msg=0))
    chosen = {routes[s]: round(x[s].value(), 3)
              for s in routes if x[s].value() > 1e-6}
    return model, chosen
# [/model]

if __name__ == "__main__":
    # [run]
    total = lambda r: FIXED + PER_KM * route_length(r)
    print(len(feasible_routes()), "feasible customer sets")
    for relax in (False, True):
        model, chosen = solve(total, relax)
        value = pulp.value(model.objective)
        print("LP" if relax else "IP", round(value, 2))
        for r, v in chosen.items():
            print("  ", r, "km", route_length(r), "value", v)
    # [/run]
