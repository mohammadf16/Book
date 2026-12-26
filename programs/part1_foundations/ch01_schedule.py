# [main]
from sepidar import dist, SPEED, SERVICE, READY, DUE

def schedule(route, start=0):
    """returns (feasible, waiting, finish) and prints the timetable"""
    t, here, waiting = start, 0, 0
    for c in route:
        arrive = t + dist(here, c) / SPEED
        begin = max(arrive, READY[c])          # wait if we are early
        ok = begin <= DUE[c]
        print(f"  customer {c}: arrive {arrive:3.0f}  begin {begin:3.0f}  "
              f"window [{READY[c]}, {DUE[c]}]  {'ok' if ok else 'LATE'}")
        if not ok:
            return False, waiting, None
        waiting += begin - arrive
        t, here = begin + SERVICE, c
    finish = t + dist(here, 0) / SPEED
    return finish <= DUE[0], waiting, finish   # depot closes at DUE[0]

for route in [(1, 3, 6), (6, 3, 1), (7, 5, 8), (5, 7, 8), (2, 4)]:
    print(route)
    print("  ->", schedule(route))
# [/main]
