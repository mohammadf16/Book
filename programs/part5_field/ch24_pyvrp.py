"""PyVRP: a benchmark file in three lines, then our own model."""
from pyvrp import Model, read, solve
from pyvrp.stop import MaxRuntime
from ch24_bench import read_vrp, read_sol, matrix, cost, valid, gap
from sepidar import (XY, DEMAND, CAPACITY, READY, DUE, SERVICE, SPEED, dist)

# [file]
def from_file(file, seconds, seed=1):
    data = read(file, round_func="round")        # the TSPLIB rule again
    return solve(data, stop=MaxRuntime(seconds), seed=seed)

# [model]
def sepidar(windows, seconds=1):
    m = Model()
    place = [m.add_location(x, y) for x, y in XY]
    depot = m.add_depot(place[0], tw_early=0, tw_late=DUE[0])
    m.add_vehicle_type(8, capacity=CAPACITY, start_depot=depot,
                       end_depot=depot, tw_early=0, tw_late=DUE[0])
    for i in range(1, 9):
        time = dict(tw_early=READY[i], tw_late=DUE[i]) if windows else {}
        m.add_client(place[i], delivery=DEMAND[i], service_duration=SERVICE,
                     name=str(i), **time)
    for i in range(9):
        for j in range(9):
            if i != j:
                m.add_edge(place[i], place[j], distance=dist(i, j),
                           duration=int(dist(i, j) / SPEED))
    return m.solve(stop=MaxRuntime(seconds), seed=1, display=False)

if __name__ == "__main__":
    xy, q, Q, _ = read_vrp("data/X-n101-k25.vrp")
    best = read_sol("data/X-n101-k25.sol")[1]
    for seconds in (1, 5, 20):
        r = from_file("data/X-n101-k25.vrp", seconds)
        print(f"PyVRP {seconds:3d} s: {r.cost()}"
              f"  vans {r.best.num_routes()}"
              f"  gap {gap(r.cost(), best):.2f}%")
    for windows in (False, True):
        r = sepidar(windows)
        print("Sepidar", "with windows:" if windows else "plain:", r.cost(),
              "km, vans", r.best.num_routes(), "feasible", r.is_feasible())
