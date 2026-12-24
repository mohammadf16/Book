# [main]
from sepidar import DEMAND, CAPACITY, FIXED, PER_KM, route_length

def split(tour):
    """best way to cut a giant tour into vehicle routes (acyclic graph)"""
    n = len(tour)
    best, cut = [0] + [float("inf")] * n, [0] * (n + 1)
    for i in range(n):                     # arc i -> j: one route i+1..j
        for j in range(i + 1, n + 1):
            route = tour[i:j]
            if sum(DEMAND[c] for c in route) > CAPACITY:
                break
            value = best[i] + FIXED + PER_KM * route_length(route)
            if value < best[j]:
                best[j], cut[j] = value, i
    plan, j = [], n
    while j:
        plan.append(tour[cut[j]:j])
        j = cut[j]
    return best, plan[::-1]

if __name__ == "__main__":
    for tour in [(2, 4, 7, 8, 5, 3, 6, 1), (1, 3, 6, 2, 4, 7, 8, 5),
                 (6, 1, 3, 5, 8, 7, 4, 2)]:
        best, plan = split(tour)
        print(tour, route_length(tour), "->", best[-1], plan)
        print("   ", best)
