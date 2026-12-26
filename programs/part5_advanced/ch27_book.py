"""How many vans to book tonight for tomorrow's unknown orders?"""
import random
from statistics import mean

BOOKED, SPOT, Q = 150, 260, 10        # price tonight, price tomorrow

# [main]
def vans_needed(sizes):
    """first-fit decreasing: a good count for small loads"""
    vans = []
    for s in sorted(sizes, reverse=True):
        for k, load in enumerate(vans):
            if load + s <= Q:
                vans[k] += s
                break
        else:
            vans.append(s)
    return len(vans)

def days(n, seed):
    """n scenarios of tomorrow: 12 customers, each orders or not"""
    rng = random.Random(seed)
    return [vans_needed([rng.choice((2, 3, 4, 5, 6)) for _ in range(12)
                         if rng.random() < .6]) for _ in range(n)]

def cost(book, need):
    return BOOKED * book + SPOT * max(0, need - book)

def cvar(costs, share=.05):
    """mean of the worst `share` of the days"""
    worst = sorted(costs)[-max(1, round(share * len(costs))):]
    return mean(worst)

def choose(sample, risk=0):
    """best booking; risk = weight of CVaR against the mean"""
    def value(book):
        c = [cost(book, need) for need in sample]
        return (1 - risk) * mean(c) + risk * cvar(c)
    return min(range(9), key=value)
# [/main]

if __name__ == "__main__":
    truth = days(100_000, 0)
    print("vans needed, share of days:")
    print("  ", *(f"{k}: {100 * truth.count(k) / len(truth):.1f} %"
                  for k in range(1, 8)))
    print("average", round(mean(truth), 2))
    for book in range(2, 7):
        c = [cost(book, n) for n in truth]
        print(f"book {book}: mean {mean(c):.0f}  worst 5 % {cvar(c):.0f}")
    print("cheapest:", choose(truth), " careful:", choose(truth, .5))
    for n in (5, 20, 100):
        picks = [choose(days(n, s)) for s in range(1, 201)]
        print(f"{n} scenarios choose",
              {k: picks.count(k) for k in sorted(set(picks))})
