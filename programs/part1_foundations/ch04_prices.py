# [main]
from ch03_routes import solve
from sepidar import FIXED, PER_KM, DEMAND, dist, route_length

total = lambda r: FIXED + PER_KM * route_length(r)
model, _ = solve(total, relax=True)
price = {c: model.constraints[f"visit{c}"].pi for c in range(1, 9)}
print("sum of prices", round(sum(price.values()), 2))
for c, p in price.items():
    print(f"customer {c}: price {p:6.1f}  alone {total((c,)):4d}  "
          f"demand {DEMAND[c]}  distance {dist(0, c)}")

def reduced_cost(route):
    return total(route) - sum(price[c] for c in route)

for r in [(2, 4), (7, 5, 8), (1, 3, 6), (5, 6, 7), (1, 6), (1, 3, 8)]:
    print(r, "reduced cost", round(reduced_cost(r), 1))
# [/main]
