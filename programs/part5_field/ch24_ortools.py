"""The same instance with the routing library of OR-Tools."""
import sys
from ortools.constraint_solver import pywrapcp, routing_enums_pb2 as kind
from ch24_bench import read_vrp, read_sol, matrix, cost, valid, gap

# [main]
def solve(D, q, Q, vans, seconds):
    nodes = pywrapcp.RoutingIndexManager(len(q), vans, 0)
    model = pywrapcp.RoutingModel(nodes)
    arc = model.RegisterTransitCallback(
        lambda a, b: D[nodes.IndexToNode(a)][nodes.IndexToNode(b)])
    load = model.RegisterUnaryTransitCallback(
        lambda a: q[nodes.IndexToNode(a)])
    model.SetArcCostEvaluatorOfAllVehicles(arc)
    model.AddDimension(load, 0, Q, True, "load")
    p = pywrapcp.DefaultRoutingSearchParameters()
    p.first_solution_strategy = kind.FirstSolutionStrategy.SAVINGS
    p.local_search_metaheuristic = \
        kind.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    p.time_limit.seconds = seconds
    found = model.SolveWithParameters(p)
    plan = []
    for k in range(vans):
        i, r = model.Start(k), []
        while not model.IsEnd(i):
            r.append(nodes.IndexToNode(i))
            i = found.Value(model.NextVar(i))
        if len(r) > 1:
            plan.append(r[1:])
    return plan

if __name__ == "__main__":
    xy, q, Q, _ = read_vrp("data/X-n101-k25.vrp")
    best, D = read_sol("data/X-n101-k25.sol")[1], matrix(xy)
    for seconds in map(int, sys.argv[1:] or (5, 20)):
        plan = solve(D, q, Q, 30, seconds)
        assert valid(plan, q, Q)
        print(f"OR-Tools {seconds:3d} s: {cost(D, plan)}  vans {len(plan)}"
              f"  gap {gap(cost(D, plan), best):.2f}%")
