"""Consistent routes: the same driver, about the same hour."""
from math import inf
from plans import best_orders, best_plan
from sepidar import SPEED, SERVICE, dist, route_length

# [main]
WEEK = {"Mon": (1, 2, 3, 4, 5, 6, 7, 8), "Tue": (1, 3, 5, 8),
        "Wed": (1, 2, 4, 6, 7, 8), "Thu": (2, 3, 5, 6)}

def arrivals(route):
    now, here, out = 0, 0, {}
    for j in route:
        now += dist(here, j) / SPEED
        out[j], here = now, j
        now += SERVICE
    return out

def daily():
    """every day planned on its own"""
    table = best_orders(route_length)
    return {day: min(best_plan(table, vans, who) for vans in (1, 2, 3))[1]
            for day, who in WEEK.items()}

def template(master):
    """keep driver and order of the master plan, skip who is absent"""
    return {day: [[i for i in r if i in who] for r in master]
            for day, who in WEEK.items()}

def report(plans):
    """(km of the week, largest difference in a customer's hour)"""
    km = sum(route_length(r) for p in plans.values() for r in p if r)
    times = {}
    for plan in plans.values():
        for r in plan:
            for i, t in arrivals(r).items():
                times.setdefault(i, []).append(t)
    gap = max(max(t) - min(t) for t in times.values())
    return km, round(gap)
# [/main]

if __name__ == "__main__":
    alone = daily()
    for name, plans in (("each day alone", alone),
                        ("Monday repeated", template(alone["Mon"]))):
        print(name, "-> km, minutes:", report(plans))
        for day, plan in plans.items():
            print("  ", day, plan)
