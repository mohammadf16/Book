# [main]
from sepidar import dist, SPEED, SERVICE, READY, DUE

def best_departure(route):
    """latest useful departure: finish time stays, waiting disappears"""
    t, here, waited, slack = 0, 0, 0, float("inf")
    for c in route:
        arrive = t + dist(here, c) / SPEED
        begin = max(arrive, READY[c])
        if begin > DUE[c]:
            return None                        # infeasible order
        waited += begin - arrive
        slack = min(slack, DUE[c] - begin + waited)
        t, here = begin + SERVICE, c
    finish = t + dist(here, 0) / SPEED
    if finish > DUE[0]:
        return None                            # depot already closed
    shift = min(slack, waited)
    return shift, finish, finish - shift       # leave, return, duration

for route in [(6, 3, 1), (5, 7, 8), (2, 4)]:
    print(route, best_departure(route))
# [/main]
