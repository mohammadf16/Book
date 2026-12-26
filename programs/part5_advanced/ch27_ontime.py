"""Random travel times: the chance of being on time."""
from math import inf
from plans import best_orders, best_plan
from sepidar import READY, DUE, SERVICE, SPEED, dist, route_length

# [main]
FACTOR = {0.8: .25, 1.0: .50, 1.4: .20, 2.0: .05}   # traffic of one leg

def add_leg(now, minutes):
    """distribution of the arrival time after one more leg"""
    out = {}
    for t, p in now.items():
        for f, q in FACTOR.items():
            key = round(t + f * minutes)
            out[key] = out.get(key, 0) + p * q
    return out

def on_time(route, leave=0):
    """chance that each customer is reached before closing"""
    now, here, result = {leave: 1.0}, 0, {}
    for j in route:
        now = add_leg(now, dist(here, j) / SPEED)
        result[j] = sum(p for t, p in now.items() if t <= DUE[j])
        begin = {}
        for t, p in now.items():             # early vans wait
            s = max(t, READY[j]) + SERVICE
            begin[s] = begin.get(s, 0) + p
        now, here = begin, j
    return result

def reliable(level):
    """shortest routes that are on time with at least this chance"""
    def cost(route):
        good = min(on_time(route).values()) >= level
        return route_length(route) if good else inf
    return best_orders(cost)
# [/main]

if __name__ == "__main__":
    mean = sum(f * p for f, p in FACTOR.items())
    print("mean factor", round(mean, 3))
    for route in ((6, 3, 1), (2, 4), (5, 7, 8)):
        print(route, {j: round(p, 3) for j, p in on_time(route).items()})
    print("leaving 15 minutes earlier:",
          {j: round(p, 3) for j, p in on_time((5, 7, 8), -15).items()})
    for level in (.8, .9, .95, .99):
        table, found = reliable(level), []
        for vans in range(3, 7):
            km, plan = best_plan(table, vans)
            if km < inf:
                found.append((150 * vans + 4 * km, vans, km, plan))
        print(level, "->", *(min(found) if found else ["impossible"]))
