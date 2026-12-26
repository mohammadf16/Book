"""Driving, breaks and night rests: when does the truck arrive?"""
import heapq

# [rules]
STEP = 15                                  # minutes
BLOCK, BREAK = 270, 45                     # at most 4.5 h, then 45 min
DAY, REST = 540, 660                       # at most 9 h, then 11 h rest

def simple(drive):
    """hours of driving in one go: rest only when a rule forces it"""
    now = since = today = 0
    while drive > 0:
        go = min(drive, BLOCK - since, DAY - today)
        now, drive = now + go, drive - go
        since, today = since + go, today + go
        if drive > 0:
            if today == DAY:
                now, since, today = now + REST, 0, 0
            else:
                now, since = now + BREAK, 0
    return now
# [/rules]

# [plan]
def earliest(legs, start=0, clever=True):
    """legs: (drive, opens, closes, work). Dijkstra over
    (leg, minutes left, driven since the last break, driven today)"""
    heap, seen = [(start, 0, legs[0][0], 0, 0, ())], set()
    while heap:
        now, leg, left, since, today, log = heapq.heappop(heap)
        state = leg, left, since, today
        if state in seen:
            continue
        seen.add(state)
        if left == 0:
            _, opens, closes, work = legs[leg]
            begin = max(now, opens)
            if now <= closes:
                wait = begin - now         # waiting may count as a break
                s, t = (0, today) if wait >= BREAK else (since, today)
                s, t = (0, 0) if wait >= REST else (s, t)
                end = begin + work
                if leg + 1 == len(legs):
                    return end, log + ((begin, f"customer {leg + 1}"),)
                heapq.heappush(heap, (end, leg + 1, legs[leg + 1][0],
                                      s, t, log + ((begin,
                                      f"customer {leg + 1}"),)))
        elif since < BLOCK and today < DAY:
            heapq.heappush(heap, (now + STEP, leg, left - STEP,
                                  since + STEP, today + STEP, log))
        forced = since == BLOCK or today == DAY
        if left and (clever or forced):
            heapq.heappush(heap, (now + BREAK, leg, left, 0, today,
                                  log + ((now, "break"),)))
            heapq.heappush(heap, (now + REST, leg, left, 0, 0,
                                  log + ((now, "rest"),)))
    return None
# [/plan]

def clock(m):
    return f"{m // 60:02d}:{m % 60:02d}"

if __name__ == "__main__":
    for h in (4.5, 5, 9, 9.5, 13, 20):
        m = simple(int(h * 60))
        print(f"{h:4} h of driving takes {m // 60} h {m % 60:02d} min")
    trip = [(180, 600, 660, 30), (180, 0, 840, 30)]
    for clever in (False, True):
        r = earliest(trip, 390, clever)
        print("breaks chosen freely" if clever else "breaks when forced")
        for t, what in r[1] if r else [(840, "customer 2 has closed")]:
            print("  ", clock(t), what)
    late = [trip[0], (180, 0, 9999, 30)]
    print("forced breaks would arrive at",
          clock(earliest(late, 390, False)[1][-1][0]))
