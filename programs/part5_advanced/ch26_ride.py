"""Shared taxi: when to leave so that nobody waits in the van too long."""
# [main]
def schedule(stops, drive):
    """stops: (earliest, latest, service). Returns start times and the
    slack: how much later the trip could begin (Cordeau and Laporte)"""
    def run(leave):
        begin, wait, now = [], [], leave
        for k, (e, _, work) in enumerate(stops):
            now += drive[k]
            begin.append(max(now, e))
            wait.append(begin[-1] - now)
            now = begin[-1] + work
        return begin, wait
    begin, wait = run(0)
    if any(b > l for b, (_, l, _) in zip(begin, stops)):
        return None
    slack, waited = float("inf"), 0
    for (_, latest, _), b, w in zip(stops, begin, wait):
        waited += w
        slack = min(slack, latest - b + waited)
    later = min(slack, waited)               # shift by the useful part only
    return later, run(later)[0]

def rides(stops, begin, pairs):
    """minutes in the van: from leaving the pick-up to the drop-off"""
    return [begin[d] - begin[p] - stops[p][2] for p, d in pairs]
# [/main]

if __name__ == "__main__":
    #        earliest latest service        pick a, pick b, drop a, drop b
    stops = [(0, 60, 3), (40, 70, 3), (0, 120, 3), (0, 120, 3)]
    drive = [10, 15, 12, 18]
    pairs = [(0, 2), (1, 3)]
    naive = [10, 40, 55, 76]
    print("leave at once :", naive, "rides", rides(stops, naive, pairs))
    later, begin = schedule(stops, drive)
    print("leave", later, "later:", begin, "rides",
          rides(stops, begin, pairs))
