"""Estimate a distance from features: least squares on solved cases."""
import random
from math import hypot, sqrt
from statistics import mean
import numpy as np
from ch28_square import solve

# [main]
def case(seed):
    """one random problem, its features and its solved length"""
    rng = random.Random(seed)
    n, cap = rng.randint(15, 70), rng.randint(40, 150)
    side = rng.choice((50, 100, 150))
    far = rng.choice((0, 0, 1))              # depot sometimes outside
    xy = [(-side / 2, side / 2) if far else (side / 2, side / 2)]
    xy += [(rng.random() * side, rng.random() * side) for _ in range(n)]
    q = [0] + [rng.randint(1, 19) for _ in range(n)]
    vans = -(-sum(q) // cap)
    out = mean(hypot(x - xy[0][0], y - xy[0][1]) for x, y in xy[1:])
    features = [2 * out * vans, sqrt(n) * side, out]
    return features, solve(xy, q, cap, vans + 3, 400)

def fit(cases):
    X = np.array([f for f, _ in cases])
    y = np.array([v for _, v in cases])
    w = 1 / y                                # relative errors count
    return np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]

def error(coefficients, cases):
    return mean(abs(float(np.dot(coefficients, f)) / v - 1)
                for f, v in cases)
# [/main]

if __name__ == "__main__":
    known, new = [case(s) for s in range(60)], [case(s)
                                                for s in range(100, 130)]
    beta = fit(known)
    print("coefficients:", *(f"{b:.3f}" for b in beta))
    print(f"formula    {100 * error([1, .57, 0], new):.1f} % on new cases")
    print(f"regression {100 * error(beta, new):.1f} % on new cases")
    for size in (5, 10, 20):
        print(f"learned from {size:2d} cases: "
              f"{100 * error(fit(known[:size]), new):.1f} %")
