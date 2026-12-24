# [main]
import heapq

def search(n, start, goal, walls, guess):
    """shortest walk on an n x n street grid; guess = lower bound to goal"""
    dist, heap, done = {start: 0}, [(guess(start), 0, start)], set()
    while heap:
        _, d, (x, y) = heapq.heappop(heap)
        if (x, y) in done:
            continue
        done.add((x, y))
        if (x, y) == goal:
            return d, len(done)
        for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if p in walls or not (0 <= p[0] < n and 0 <= p[1] < n):
                continue
            if d + 1 < dist.get(p, float("inf")):
                dist[p] = d + 1
                heapq.heappush(heap, (d + 1 + guess(p), d + 1, p))

n, start, goal = 60, (20, 30), (50, 40)
river = {(35, y) for y in range(60) if y not in (12, 45)}   # two bridges
manhattan = lambda p: abs(p[0] - goal[0]) + abs(p[1] - goal[1])
print("Dijkstra  (length, settled)", search(n, start, goal, river,
                                            lambda p: 0))
print("A*        (length, settled)", search(n, start, goal, river,
                                            manhattan))
