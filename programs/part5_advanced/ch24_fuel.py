"""Fuel: a physical model, the best speed and the order of the stops."""
from plans import best_orders, best_plan
from sepidar import DEMAND, dist, route_length

# [model]
CURB, PALLET = 6350, 400            # kg: empty truck, one pallet
SPIN = 0.2 * 33 * 5                 # engine friction x speed x size
ROLL = 9.81 * 0.01                  # rolling resistance (flat road)
AIR = 0.5 * 0.7 * 1.2041 * 3.912    # air drag
DRIVE = 1000 * 0.4 * 0.9            # efficiency of gears and engine
LITRE = 1 / (44 * 737)              # litres per unit of energy

def litres(km, load_kg, kmh):
    v, metres = kmh / 3.6, km * 1000
    engine = SPIN / v
    weight = ROLL * (CURB + load_kg) / DRIVE
    air = AIR * v ** 2 / DRIVE
    return LITRE * metres * (engine + weight + air)

def best_speed(wage=0):
    """km/h; wage = driver cost per hour, in units of one litre"""
    engine = SPIN + wage / (3600 * LITRE)
    return 3.6 * (engine * DRIVE / (2 * AIR)) ** (1 / 3)
# [/model]

# [order]
def route_fuel(route, kmh=30):
    load, total = sum(DEMAND[i] for i in route), 0
    for i, j in zip((0,) + tuple(route), tuple(route) + (0,)):
        total += litres(dist(i, j), load * PALLET, kmh)
        load -= DEMAND[j]
    return total
# [/order]

if __name__ == "__main__":
    print("litres per 100 km, empty truck")
    for v in (20, 30, 40, 55, 70, 90):
        print(f"  {v:3d} km/h  {litres(100, 0, v):6.2f}")
    print("one extra tonne:", round(litres(100, 1000, 55)
                                    - litres(100, 0, 55), 2))
    for wage in (0, 5, 10):
        print("wage", wage, "best speed", round(best_speed(wage), 1))
    for r in ((1, 3, 6), (6, 3, 1), (2, 4), (4, 2), (7, 5, 8), (8, 5, 7)):
        print(r, route_length(r), "km", round(route_fuel(r), 3), "l")
    fuel, plan = best_plan(best_orders(route_fuel), 3)
    print("least fuel:", round(fuel, 2), plan,
          sum(map(route_length, plan)), "km")
