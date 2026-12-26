"""Sepidar with morning traffic and time windows."""
from math import inf
from ch24_traffic import arrive
from plans import best_orders, best_plan
from sepidar import READY, DUE, SERVICE, dist, route_length

# [main]
FREE = [(inf, 30)]
MORNING = [(90, 20), (480, 36), (inf, 20)]    # rush hours at both ends

def drive(route, speeds, leave=0, windows=True):
    """(minutes on the road, customers served late)"""
    now, late = leave, []
    for i, j in zip((0,) + tuple(route), tuple(route) + (0,)):
        now = arrive(now, dist(i, j), speeds)
        if j:
            if windows:
                now = max(now, READY[j])
                if now > DUE[j]:
                    late.append(j)
            now += SERVICE
    return now - leave, late

def shortest(speeds):
    def cost(route):
        return inf if drive(route, speeds)[1] else route_length(route)
    return best_orders(cost)

def quickest(speeds, windows, starts=(0,)):
    """least total time on duty; each van may choose when to leave"""
    def cost(route):
        times = [drive(route, speeds, s, windows) for s in starts]
        return min((t for t, late in times if not late), default=inf)
    return best_orders(cost)
# [/main]

if __name__ == "__main__":
    km, plan = best_plan(shortest(FREE), 3)
    print("plan for 30 km/h:", km, "km", plan)
    for route in plan:
        print("  ", route, "late in traffic:", drive(route, MORNING)[1])
    for vans in (3, 4, 5):
        found = best_plan(shortest(MORNING), vans)
        print(vans, "vans, traffic known:", *found)
    print("no windows, least time on duty")
    for name, starts in (("  all leave 08:00", (0,)),
                         ("  leave any time ", range(0, 181, 5))):
        t, plan = best_plan(quickest(MORNING, False, starts), 3)
        print(name, round(t), "min,", sum(map(route_length, plan)), "km",
              plan)
