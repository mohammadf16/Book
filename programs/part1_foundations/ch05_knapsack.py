# [main]
def branch_and_bound(value, weight, capacity):
    """items must be sorted by value/weight, best first"""
    assert all(v == int(v) for v in value)     # int(z) below needs it
    n, best, nodes = len(value), [0, ()], []

    def bound(k, room, val):           # greedy LP bound on items k, ...
        for i in range(k, n):
            if weight[i] > room:
                return val + value[i] * room / weight[i]
            room, val = room - weight[i], val + value[i]
        return val

    def explore(k, room, val, chosen):
        if val > best[0]:              # every node is a feasible load
            best[:] = [val, chosen]
        z = bound(k, room, val)
        nodes.append((chosen, k, round(z, 2)))
        if k == n or int(z) <= best[0]:
            return                     # pruned by bound
        if weight[k] <= room:
            explore(k + 1, room - weight[k], val + value[k],
                    chosen + (k + 1,))
        explore(k + 1, room, val, chosen)

    explore(0, capacity, 0, ())
    return best, nodes

if __name__ == "__main__":
    best, nodes = branch_and_bound([26, 21, 15, 28, 12],
                                   [4, 4, 3, 8, 7], 15)
    print("best value", best[0], "items", best[1], "nodes", len(nodes))
# [/main]
if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        for x in nodes: print(x)
