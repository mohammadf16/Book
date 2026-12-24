# [main]
from sepidar import DEMAND, CAPACITY, route_length, plan_cost

plans = {
    "dispatcher": [(1, 3, 8), (2, 4), (5, 6, 7)],
    "optimal":    [(1, 3, 6), (2, 4), (7, 5, 8)],
}
for name, plan in plans.items():
    served = sorted(c for r in plan for c in r)
    loads = [sum(DEMAND[c] for c in r) for r in plan]
    assert served == list(range(1, 9)), "every customer exactly once"
    assert max(loads) <= CAPACITY, "capacity"
    km = sum(map(route_length, plan))
    print(f"{name:11s} km={km:4d}  cost={plan_cost(plan):5d}  "
          f"loads={loads}  fill={sum(loads)/CAPACITY/len(plan):.0%}  "
          f"km/pallet={km/sum(loads):.2f}")
# [/main]
