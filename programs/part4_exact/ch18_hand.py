# [main]
XY = [(0, 0), (-2, 4), (1, -3), (5, -1), (0, 4)]
PRICE = [0, 9, 11, 5, 5]
WINDOW = [(0, 40), (6, 10), (4, 20), (8, 14), (4, 9)]
N = range(1, 5)

def d(i, j):
    return abs(XY[i][0] - XY[j][0]) + abs(XY[i][1] - XY[j][1])

def label(windows=True, near=None, stops=4):
    """labels: (cost, time, node, memory, path); time order"""
    todo, kept, log = [(0, 0, 0, frozenset(), ())], {i: [] for i in N}, []
    while todo:
        todo.sort(key=lambda x: (len(x[4]) if not windows else x[1], x[0]))
        c, t, i, seen, path = todo.pop(0)
        if i:
            beaten = [p for cc, tt, s, p in kept[i]
                      if cc <= c and tt <= t and s <= seen]
            log.append((path, t, c, c + d(i, 0), beaten[:1]))
            if beaten:
                continue
            kept[i].append((c, t, seen, path))
        for j in N:
            if j == i or j in seen or len(path) == stops:
                continue
            arrive = max(WINDOW[j][0], t + d(i, j)) if windows else t + 1
            if windows and arrive > WINDOW[j][1]:
                continue
            memory = (seen & near[j] if near else seen) | {j}
            if windows:                        # out of reach counts as seen
                memory |= {k for k in N if arrive + d(j, k) > WINDOW[k][1]}
            todo.append((c + d(i, j) - PRICE[j], arrive, j,
                         frozenset(memory), path + (j,)))
    return log

if __name__ == "__main__":
    print("path  time  cost  closed  dominated by")
    for path, t, c, closed, by in label():
        print(path, t, c, closed, *by)
    memories = {"only itself": {i: {i} for i in N},
                "two nearest": {1: {1, 4}, 2: {2, 3}, 3: {2, 3}, 4: {1, 4}},
                "2 added": {1: {1, 2, 4}, 2: {2, 3},
                            3: {2, 3}, 4: {1, 2, 4}},
                "everyone": None}
    for name, near in memories.items():
        log = label(False, near)
        print(f"{name:12s} labels {len(log):3d}  best",
              min((closed, path) for path, _, _, closed, _ in log))
