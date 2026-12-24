"""One price, five plans: cutting planes with and without smoothing."""
# [main]
PLANS = {"A": (20, 6), "B": (32, 3), "C": (48, 1), "D": (72, -1),
         "E": (120, -4)}                       # value at price u: c + g u

def master(known):
    """highest point of the lower envelope of the known lines"""
    best = (0.0, min(PLANS[k][0] for k in known))
    for a in known:
        for b in known:
            (c, g), (d, h) = PLANS[a], PLANS[b]
            if g > h:
                u = (d - c) / (g - h)
                z = min(PLANS[k][0] + PLANS[k][1] * u for k in known)
                best = max(best, (u, z), key=lambda t: t[1])
    return best

def run(alpha):
    known, centre, bound = {"A", "E"}, None, -1e9
    while True:
        u, z = master(known)
        w = u if centre is None else alpha * centre + (1 - alpha) * u
        value, plan = min((c + g * w, k) for k, (c, g) in PLANS.items())
        print(f"  master {z:6.2f} at {u:5.2f} | ask {w:5.2f}"
              f" -> {plan} {value:6.2f}")
        if value > bound:
            bound, centre = value, w
        if z - bound < 1e-9:
            return
        if plan in known:                      # wrong price: ask u itself
            w = u
            value, plan = min((c + g * w, k)
                              for k, (c, g) in PLANS.items())
            print(f"  {'again':>22s} | ask {w:5.2f} -> {plan} {value:6.2f}")
            if value > bound:
                bound, centre = value, w
            if z - bound < 1e-9:
                return
        known.add(plan)

for a in (0, 0.5):
    print("weight of the centre", a)
    run(a)
