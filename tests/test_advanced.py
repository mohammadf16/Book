"""Part five: every method against a second, independent one."""
from itertools import combinations, permutations, product
import math
import random
import pytest
from race import instance, length, check, Q
from sepidar import DEMAND, CAPACITY, dist, route_length

# ---- metaheuristics of chapter 14
@pytest.mark.parametrize("name", ["variable", "grasp", "guided", "ants"])
def test_more_metaheuristics(name):
    from ch12_savings import savings
    from ch14_more import METHODS
    _, q, D = instance(3)
    start = savings(lambda i, j: D[i][j], q, Q)
    plan, steps = METHODS[name](D, q, Q, start, 1, 1)
    check(q, plan)
    assert steps and 1130.0 <= length(D, plan) <= length(D, start) + 1e-6

def test_relinking_meets_a_better_plan():
    from ch14_anneal import cost
    from ch14_ils import split
    from ch14_more import relink
    D = [[dist(i, j) for j in range(9)] for i in range(9)]
    a, b = [3, 1, 6, 4, 2, 7, 5, 8], [1, 8, 7, 2, 4, 5, 3, 6]
    value = lambda tour: cost(D, split(D, DEMAND, CAPACITY, tour))
    assert (value(a), value(b)) == (102, 110)
    assert cost(D, relink(D, DEMAND, CAPACITY, a, b)) == 100

# ---- chapter 23
def test_facets_of_small_tours():
    from ch23_faces import tours, dimension
    for n in (4, 5, 6):
        points = next(a for a in tours(n) if hasattr(a, "shape"))
        assert dimension(points) == n * (n - 3) // 2

@pytest.mark.parametrize("n, seed, vans, best", [
    (15, 1, 3, 608), (15, 2, 3, 538), (20, 3, 4, 740),
    (25, 5, 5, 914), (25, 6, 6, 906)])
def test_branch_and_cut_against_pyvrp(n, seed, vans, best):
    """no plan of a very different solver beats the proved optimum"""
    pytest.importorskip("pyvrp")
    from pyvrp import Model
    from pyvrp.stop import MaxIterations
    from ch23_branchcut import field
    D, q, K = field(n, 80, seed)
    assert K == vans
    m = Model()
    place = [m.add_location(i, i) for i in range(n + 1)]
    depot = m.add_depot(place[0])
    m.add_vehicle_type(K, capacity=80, start_depot=depot, end_depot=depot)
    for i in range(1, n + 1):
        m.add_client(place[i], delivery=q[i])
    for i, j in permutations(range(n + 1), 2):
        m.add_edge(place[i], place[j], distance=D[i][j])
    found = m.solve(stop=MaxIterations(1500), seed=1, display=False)
    assert found.is_feasible() and found.cost() == best

def test_benders_finds_the_best_sites():
    from ch23_benders import subproblem
    rent, pay = [9, 5, 9], {}
    for k in (1, 2, 3):
        for sites in combinations(range(3), k):
            pay[sites] = subproblem(sites)[0] + sum(rent[s] for s in sites)
    assert min(pay.values()) == pay[1, 2] == 34

# ---- chapter 24
def test_nobody_overtakes():
    from ch24_traffic import arrive, naive
    times = [arrive(t, 12) for t in range(0, 181)]
    assert times == sorted(times)
    trap = [naive(t, 12) for t in range(0, 181)]
    assert trap != sorted(trap)

def test_best_speed_by_search():
    from ch24_fuel import best_speed, litres
    v = min((k / 10 for k in range(200, 1200)),
            key=lambda v: litres(100, 0, v))
    assert best_speed() == pytest.approx(v, abs=.1)

def test_driver_rules():
    from ch24_hours import simple
    assert simple(4.5 * 60) == 4.5 * 60
    assert simple(9 * 60) == 9.75 * 60
    assert simple(9.5 * 60) == 21.25 * 60

# ---- chapter 25
def test_orienteering_by_enumeration():
    from ch25_choose import shortest_tours, orienteering, PRIZE
    tour = shortest_tours()
    every = {frozenset(g): min(map(route_length, permutations(g)))
             for k in range(1, 7) for g in combinations(range(1, 9), k)}
    for limit in (20, 30, 40, 50):
        best = max(sum(PRIZE[i] for i in g)
                   for g, km in every.items() if km <= limit)
        assert orienteering(tour, limit)[0] == best

# ---- chapter 27
def test_two_ways_to_the_expected_tour():
    from ch27_apriori import expected, by_scenarios
    rng = random.Random(1)
    p = [1] + [rng.random() for _ in range(8)]
    for _ in range(5):
        route = rng.sample(range(1, 9), 5)
        assert expected(route, p) == pytest.approx(by_scenarios(route, p))

def test_robust_plan_survives_every_surprise():
    from ch27_robust import robust, EXTRA
    for gamma in (1, 2):
        _, plan = robust(gamma)
        for route in plan:
            for up in product((0, 1), repeat=len(route)):
                if sum(up) <= gamma:
                    assert sum(DEMAND[i] + u * EXTRA[i]
                               for i, u in zip(route, up)) <= CAPACITY

# ---- chapter 28
def test_route_length_formulas():
    from ch28_square import one_tour, many_tours, random_points
    assert one_tour(400, 100) == pytest.approx(2 * one_tour(100, 100))
    xy = random_points(50, 1)
    far = sum(math.dist(xy[0], p) for p in xy[1:]) / (len(xy) - 1)
    a, b = many_tours(xy, 5, 1e4)
    assert a == pytest.approx(10 * far)
    assert b == pytest.approx(.57 * 100 * math.sqrt(len(xy) - 1))

def test_districts_have_equal_loads():
    from ch28_districts import sectors
    xy, q, _ = instance(2)
    parts = sectors(xy, q, 4)
    assert sorted(i for p in parts for i in p) == list(range(1, len(xy)))
    loads = [sum(q[i] for i in p) for p in parts]
    assert max(loads) - min(loads) <= 2 * max(q)
