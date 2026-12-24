# [main]
from dataclasses import dataclass
from sepidar import SERVICE, DEMAND, READY, DUE
from ch10_vrptw import travel

@dataclass
class Seg:
    first: int
    last: int
    load: int
    time: int           # travel + service + waiting
    early: int          # earliest start that gives this duration
    late: int           # latest start without more lateness
    warp: int           # minutes of lateness

def one(i):
    if i == 0:
        return Seg(0, 0, 0, 0, READY[0], DUE[0], 0)
    return Seg(i, i, DEMAND[i], SERVICE, READY[i], DUE[i], 0)

def join(a, b):
    """data of a followed by b in constant time"""
    t = travel(a.last, b.first)
    gap = a.time - a.warp + t               # start of a -> start of b
    wait = max(b.early - gap - a.late, 0)
    warp = max(a.early + gap - b.late, 0)
    return Seg(a.first, b.last, a.load + b.load,
               a.time + b.time + t + wait,
               max(b.early - gap, a.early) - wait,
               min(b.late - gap, a.late) + warp,
               a.warp + b.warp + warp)
# [run]
if __name__ == "__main__":
    s = one(0)
    for i in (6, 3, 1, 0):
        s = join(s, one(i))
        print("after", i, s)
    head, tail = join(one(0), one(6)), join(one(1), one(0))
    print("without 3:", join(head, tail))
    s = one(0)
    for i in (6, 5, 0):
        s = join(s, one(i))
    print("6 then 5:", s)
