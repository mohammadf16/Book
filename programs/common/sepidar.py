"""Running example of the book: Sepidar distribution (fictional).
Distances are city-block kilometres; times are minutes after 08:00."""
XY = [(0, 0), (6, 4), (-4, 1), (11, 4), (-3, -5),
      (11, -8), (7, 10), (2, -6), (5, -4)]        # 0 is the depot
DEMAND = [0, 2, 5, 2, 5, 2, 6, 2, 4]              # pallets
CAPACITY = 10                                     # pallets per vehicle
FIXED, PER_KM = 150, 4                            # cost units

def dist(i, j):
    return abs(XY[i][0] - XY[j][0]) + abs(XY[i][1] - XY[j][1])

def route_length(route):
    stops = [0] + list(route) + [0]
    return sum(dist(a, b) for a, b in zip(stops, stops[1:]))

def plan_cost(plan):
    return FIXED * len(plan) + PER_KM * sum(map(route_length, plan))

SPEED = 0.5                                       # km per minute (30 km/h)
SERVICE = 15                                      # minutes at each customer
READY = [0, 150, 30, 90, 60, 0, 0, 30, 120]       # earliest service start
DUE = [540, 270, 90, 210, 150, 60, 90, 90, 210]   # latest service start
