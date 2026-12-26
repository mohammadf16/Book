"""Constraint programming: domains by hand, then CP-SAT with a circuit."""
from ortools.sat.python import cp_model
from sepidar import DEMAND, CAPACITY, READY, DUE, SERVICE, SPEED, dist

# [propagate]
TRAVEL = [[0, 20, 25, 15, 10, 25], [20, 0, 35, 5, 10, 25],
          [25, 35, 0, 30, 35, 50], [15, 5, 30, 0, 5, 20],
          [10, 10, 35, 5, 0, 15], [25, 25, 50, 20, 15, 0]]
OPEN = {1: (30, 90), 2: (30, 60), 3: (150, 240), 4: (150, 180),
        5: (120, 210)}
WORK = 20

def propagate(window, before):
    """tighten start times until nothing changes; None = contradiction"""
    window, changed = dict(window), True
    while changed:
        changed = False
        for i in window:
            for j in window:
                if i == j:
                    continue
                (a, b), (c, e) = window[i], window[j]
                need = WORK + TRAVEL[i][j]
                if a + need > e and (j, i) not in before:
                    before = before | {(j, i)}       # i cannot be first
                    changed = True
                if (i, j) in before:
                    new = max(c, a + need), min(b, e - need)
                    if new != (c, b):
                        window[j], window[i] = (new[0], e), (a, new[1])
                        changed = True
                    if new[0] > e or new[1] < a or (j, i) in before:
                        return None, before
    return window, before
# [/propagate]

# [circuit]
def solve(vans, seconds=20):
    m, n = cp_model.CpModel(), len(DEMAND)
    start = [m.new_int_var(READY[i], DUE[i], f"t{i}") for i in range(n)]
    load = [m.new_int_var(DEMAND[i], CAPACITY, f"u{i}") for i in range(n)]
    arcs, cost = [], []
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            go = m.new_bool_var(f"{i}-{j}")
            arcs.append((i, j, go))
            cost.append(dist(i, j) * go)
            drive = round(dist(i, j) / SPEED)
            if j:
                leave = start[i] + SERVICE if i else 0
                m.add(start[j] >= leave + drive).only_enforce_if(go)
                before = load[i] if i else 0
                m.add(load[j] >= before + DEMAND[j]).only_enforce_if(go)
            else:
                m.add(start[i] + SERVICE + drive <= DUE[0]
                      ).only_enforce_if(go)
    m.add_multiple_circuit(arcs)
    m.add(sum(go for i, _, go in arcs if i == 0) == vans)
    m.minimize(sum(cost))
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = seconds
    s.parameters.num_workers = 1
    status = s.solve(m)
    after = {i: j for i, j, go in arcs if i and s.value(go)}
    plan = []
    for i, j, go in arcs:
        if i == 0 and s.value(go):
            r = [j]
            while after[r[-1]]:
                r.append(after[r[-1]])
            plan.append(r)
    return s.status_name(status), s.objective_value, sorted(plan)
# [/circuit]

def show(window):
    return "  ".join(f"{i}: {a}-{b}" for i, (a, b) in sorted(window.items()))

if __name__ == "__main__":
    window, before = propagate(OPEN, frozenset())
    print("forced orders  ", *(f"{a}<{b}" for a, b in sorted(before)))
    print("start windows  ", show(window))
    for first, then in ((3, 4), (4, 3)):
        w, b = propagate(window, before | {(first, then)})
        print(f"{first} before {then}     ", show(w) if w else "contradiction")
    for vans in (3, 4):
        print("Sepidar", vans, "vans:", *solve(vans))
