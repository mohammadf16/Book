"""Orders arrive during the day: go now, or wait? Policies on 300 days."""
from itertools import permutations
import numpy as np
from numba import njit
from sepidar import dist

WAVES, LATE = 9, 40              # last return; cost of an order not served
KM_PER_WAVE = 20

# [table]
def tours():
    """shortest round trip for each of the 256 sets of customers"""
    km = np.zeros(256, np.int64)
    for s in range(1, 256):
        g = [i for i in range(1, 9) if s >> (i - 1) & 1]
        best = {(1 << k, i): dist(0, i) for k, i in enumerate(g)}
        for mask in range(1, 1 << len(g)):
            for k, i in enumerate(g):
                if (mask, i) in best:
                    for h, j in enumerate(g):
                        if not mask >> h & 1:
                            key = (mask | 1 << h, j)
                            v = best[mask, i] + dist(i, j)
                            best[key] = min(best.get(key, 9e9), v)
        km[s] = min(best[(1 << len(g)) - 1, i] + dist(i, 0) for i in g)
    return km

# [policies]
@njit
def seen(wave, arrive, done):
    s = 0
    for i in range(8):
        if arrive[i] <= wave and not done >> i & 1:
            s |= 1 << i
    return s

@njit
def biggest(s, km, time):
    """the set inside s with the most orders that is back in time"""
    best, count, size = 0, 0, 1e9
    t = s
    while t:
        n = 0
        for i in range(8):
            n += t >> i & 1
        fits = -(-km[t] // KM_PER_WAVE) <= time
        if fits and (n, -km[t]) > (count, -size):
            best, count, size = t, n, km[t]
        t = (t - 1) & s
    return best

@njit
def base(wave, arrive, done, km, patient):
    """cost from this wave on when a simple rule drives the van"""
    cost = 0
    while wave < WAVES:
        s = biggest(seen(wave, arrive, done), km, WAVES - wave)
        ride = -(-km[s] // KM_PER_WAVE)
        if s == 0 or (patient and wave + ride < WAVES):
            wave += 1                            # wait for more orders
            continue
        cost, done, wave = cost + km[s], done | s, wave + ride
    for i in range(8):
        if arrive[i] < 99 and not done >> i & 1:
            cost += LATE
    return cost

@njit
def day():
    a = np.full(8, 99)
    for i in range(8):
        if np.random.random() < 0.8:
            a[i] = np.random.randint(0, 7)       # wave 0 to 6
    return a

@njit
def guess(wave, arrive):
    """a possible day that agrees with what has been seen so far"""
    b = arrive.copy()
    for i in range(8):
        if arrive[i] > wave:                     # nothing yet from i
            later = max(0, 6 - wave)
            b[i] = 99
            if np.random.random() < 0.8 * later / (0.8 * later + 1.4):
                b[i] = np.random.randint(wave + 1, 7)
    return b

# [rollout]
@njit
def rollout(arrive, km, samples):
    wave, done, cost = 0, 0, 0
    while wave < WAVES:
        s = seen(wave, arrive, done)
        futures = [guess(wave, arrive) for _ in range(samples)]
        best, choice, t = 1e18, 0, s
        while True:  # every subset, 0 is waiting
            ride = max(1, -(-km[t] // KM_PER_WAVE))
            if wave + ride <= WAVES:
                v = 0.0
                for f in futures:
                    v += min(base(wave + ride, f, done | t, km, True),
                             base(wave + ride, f, done | t, km, False))
                v = km[t] + v / samples
                if v < best - 1e-9:
                    best, choice = v, t
            if t == 0:
                break
            t = (t - 1) & s
        cost, done = cost + km[choice], done | choice
        wave += max(1, -(-km[choice] // KM_PER_WAVE))
    for i in range(8):
        if arrive[i] < 99 and not done >> i & 1:
            cost += LATE
    return cost

# [hindsight]
@njit
def hindsight(arrive, km):
    """best cost if the whole day were known in the morning"""
    value = np.full((WAVES + 1, 256), 1e9)
    for d in range(256):
        value[WAVES, d] = 0
        for i in range(8):
            if arrive[i] < 99 and not d >> i & 1:
                value[WAVES, d] += LATE
    for w in range(WAVES - 1, -1, -1):
        for d in range(256):
            value[w, d] = value[w + 1, d]
            t = s = seen(w, arrive, d)
            while t:
                ride = -(-km[t] // KM_PER_WAVE)
                if w + ride <= WAVES:
                    value[w, d] = min(value[w, d],
                                      km[t] + value[w + ride, d | t])
                t = (t - 1) & s
    return value[0, 0]

# [main]
@njit
def experiment(days, km, samples, seed):
    np.random.seed(seed)
    out = np.empty((days, 4))
    for k in range(days):
        a = day()
        out[k, 0] = base(0, a, 0, km, False)
        out[k, 1] = base(0, a, 0, km, True)
        out[k, 2] = rollout(a, km, samples)
        out[k, 3] = hindsight(a, km)
    return out

if __name__ == "__main__":
    km = tours()
    r = experiment(300, km, 100, 1)
    for name, v in zip(("go at once", "wait as long as possible", "rollout",
                        "hindsight (bound)"), r.T):
        half = 1.96 * v.std(ddof=1) / len(v) ** 0.5
        print(f"{name:25s}{v.mean():7.1f} +- {half:.1f}")
    e = r[:, 1] - r[:, 2]
    print(f"wait - rollout, same days{e.mean():7.1f} +- "
          f"{1.96 * e.std(ddof=1) / len(e) ** 0.5:.1f}\n"
          f"rollout better on {(e > 0).mean():.0%} of days,"
          f" worse on {(e < 0).mean():.0%}")
