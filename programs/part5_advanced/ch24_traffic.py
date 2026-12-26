"""Speeds that change during the day: arrival times, a trap, a detour."""
import heapq

# [arrive]
RUSH = [(90, 20), (float("inf"), 40)]      # km/h until minute 90, then 40

def arrive(leave, km, speeds=RUSH):
    """drive km kilometres from minute `leave`, changing speed on the way"""
    now = leave
    for until, speed in speeds:
        if now >= until:
            continue
        reach = (until - now) * speed / 60  # km possible in this period
        if km <= reach:
            return now + km * 60 / speed
        km, now = km - reach, until
# [/arrive]

def naive(leave, km):
    """the trap: one travel time per departure period"""
    return leave + km * 60 / (20 if leave < 90 else 40)

# [dijkstra]
ROADS = {"depot": [("centre", 6, RUSH), ("ring", 15, [(1e9, 50)])],
         "centre": [("market", 6, RUSH)],
         "ring": [("market", 5, [(1e9, 50)])]}

def earliest(start, goal, leave):
    """Dijkstra with a clock: labels are arrival times"""
    heap, done = [(leave, start, [start])], set()
    while heap:
        now, place, way = heapq.heappop(heap)
        if place == goal:
            return now, way
        if place in done:
            continue
        done.add(place)
        for nxt, km, speeds in ROADS.get(place, []):
            there = arrive(now, km, speeds)
            heapq.heappush(heap, (there, nxt, way + [nxt]))
# [/dijkstra]

def clock(m):
    return f"{8 + int(m) // 60:02d}:{m % 60:04.1f}"

if __name__ == "__main__":
    print("12 km, leave   naive    correct")
    for t in (60, 80, 89, 91, 100):
        print("     ", clock(t), clock(naive(t, 12)), clock(arrive(t, 12)))
    for t in (0, 60, 78, 79, 120):
        now, way = earliest("depot", "market", t)
        print("leave", clock(t), "arrive", clock(now), "via", way[1])
