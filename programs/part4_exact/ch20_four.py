"""Four shops: closing the gap between 30 and 32 in three ways."""
# [main]
from ch17_four import ROUTES, SHOPS, generate, reduced

START = [(i,) for i in SHOPS] + [(1, 2, 3), (2, 4), (1, 4), (3, 4)]
two_vehicles = (lambda s: 1, 2)
triple = (lambda s: -(len({1, 2, 4} & set(s)) // 2), -1)
free = [s for s in ROUTES if len(s) > 1]

def report(name, cuts=(), allowed=lambda s: True):
    print(name)
    start = START + free                       # filtered by 'allowed'
    value, price, x = generate(start, cuts, allowed)
    lowest = min(reduced(s, price, cuts) for s in ROUTES if allowed(s))
    dual = sum(price[:4]) + sum(p * b for p, (_, b) in zip(price[4:], cuts))
    print(f"  bound {value:.0f}  value of the prices {dual:.0f}"
          f"  lowest reduced cost {abs(lowest):.0f}")

report("no cut")
report("at least two vehicles", [two_vehicles])
report("triple 1 2 4", [triple])
report("1 and 2 together", allowed=lambda s: (1 in s) == (2 in s))
report("1 and 2 apart", allowed=lambda s: not {1, 2} <= set(s))
# [/main]
