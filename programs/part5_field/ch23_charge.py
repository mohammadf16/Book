"""How much to charge, and where? One fixed route, a bent charging curve."""
CURVE = [(0, 0), (40, 80), (60, 95), (90, 100)]  # minutes -> percent

def minutes(level):
    """time a flat battery needs to reach this level"""
    for (t0, a), (t1, b) in zip(CURVE, CURVE[1:]):
        if level <= b:
            return t0 + (level - a) * (t1 - t0) / (b - a)

def charge(a, b):
    return minutes(b) - minutes(a)

def plan(start, legs, station, reserve=0):
    """legs[k]: percent used on leg k; station[k]: charger after leg k?
    cheapest charging time for every level, stop by stop"""
    best = {start: (0.0, ())}
    for leg, here in zip(legs, station):
        arrive = {a - leg: v for a, v in best.items() if a - leg >= reserve}
        best = {}
        for a, (t, how) in arrive.items():
            for b in range(a, 101) if here else [a]:
                new = (t + charge(a, b), how + ((a, b),) * (b > a))
                if b not in best or new[0] < best[b][0] - 1e-9:
                    best[b] = new
    return min(best.values()) if best else None

if __name__ == "__main__":
    print("10 to 50:", charge(10, 50),
          " 50 to 90:", round(charge(50, 90), 1),
          " 90 to 100:", charge(90, 100))
    LEGS, STATION = [55, 50, 30, 20], [True, True, False, False]
    t, how = plan(100, LEGS, STATION)
    print("two chargers :", round(t, 1), how)
    print("first only   :", plan(100, LEGS, [True, False, False, False]))
    print("second only  :", plan(100, LEGS, [False, True, False, False]))
    CURVE[:] = [(0, 0), (50, 100)]               # a straight line instead
    print("straight line:", plan(100, LEGS, STATION))
    print("   first only:", plan(100, LEGS, [True, False, False, False]))
