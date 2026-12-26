"""Known answers, two independent ways, invariants and certificates."""
import json
import random
from itertools import permutations
import pytest
from race import instance, length, check, Q
from sepidar import DEMAND, CAPACITY, dist, plan_cost, route_length

BEST = {1: 1303.63, 3: 1130.05}                 # proved optimal, chapter 22

# [sample]
def test_known_answer():
    from ch30_pyvrp import sepidar
    assert sepidar(windows=False).cost() == 100
    assert sepidar(windows=True).cost() == 106

def test_two_ways_agree():
    """dynamic programming and plain counting give the same tour"""
    from ch29_drone import van
    everyone = sum(1 << i for i in range(1, 9))
    assert van(0, everyone, 0) == min(
        route_length(p) for p in permutations(range(1, 9)))

def test_names_do_not_matter():
    """renumber the customers: the savings plan has the same length"""
    from ch12_savings import savings
    _, q, D = instance(3)
    order = [0] + random.Random(1).sample(range(1, 61), 60)
    q2 = [q[i] for i in order]
    D2 = [[D[i][j] for j in order] for i in order]
    a = length(D, savings(lambda i, j: D[i][j], q, Q))
    b = length(D2, savings(lambda i, j: D2[i][j], q2, Q))
    assert a == pytest.approx(b)

# [plans]
def test_sepidar_cost():
    assert plan_cost([[1, 3, 6], [2, 4], [7, 5, 8]]) == 850

@pytest.mark.parametrize("seed", range(1, 11))
def test_savings_plan_is_valid(seed):
    from ch12_savings import savings
    _, q, D = instance(seed)
    check(q, savings(lambda i, j: D[i][j], q, Q))

@pytest.mark.parametrize("seed", [1, 3])
def test_local_search_improves(seed):
    from ch12_savings import savings
    from ch13_local import descend
    _, q, D = instance(seed)
    start = savings(lambda i, j: D[i][j], q, Q)
    plan = descend(D, q, Q, [list(r) for r in start])[0]
    check(q, plan)
    assert BEST[seed] - 0.05 <= length(D, plan) <= length(D, start) + 1e-9

@pytest.mark.parametrize("seed", [1, 3])
def test_alns_is_valid_and_repeatable_in_quality(seed):
    from ch12_savings import savings
    from ch15_alns import alns
    _, q, D = instance(seed)
    start = savings(lambda i, j: D[i][j], q, Q)
    plan = [r for r in alns(D, q, Q, [list(r) for r in start], 2, 1)[0] if r]
    check(q, plan)
    assert BEST[seed] - 0.05 <= length(D, plan) <= length(D, start) + 1e-9

# [exact]
def test_two_exact_models_agree():
    from ch09_twoindex import cvrp
    from ch11_variants import columns, choose
    answer = cvrp(9, dist, DEMAND, CAPACITY, 3, show=False)
    assert "100" in str(answer)
    assert choose([("truck", 150, 4, columns(10))]) is not None

def test_battery_only_adds_kilometres():
    from ch29_electric import best_plan
    km = [sum(k for k, _ in best_plan(b)[0]) for b in (22, 30, 42)]
    assert km == sorted(km, reverse=True) and km[-1] == 100

def test_partial_charging():
    from ch29_charge import plan
    legs = [55, 50, 30, 20]
    assert plan(100, legs, [True, True, False, False])[0] == 27.5
    assert plan(100, legs, [True, False, False, False])[0] == 67.5
    assert plan(100, legs, [False, True, False, False]) is None

def test_expected_cost_by_enumeration():
    """the recursion against all 3 ** 3 demand cases"""
    from itertools import product
    from ch29_stochastic import expected, ODDS
    for route in ((1, 3, 6), (3, 6, 1), (8, 5, 7)):
        total = 0
        for case in product(*(ODDS[i] for i in route)):
            p, km, load, at = 1.0, 0, CAPACITY, 0
            for k, (i, (need, c)) in enumerate(zip(route, case)):
                p, km, load, at = p * c, km + dist(at, i), load - need, i
                if load < 0:
                    km, load = km + 2 * dist(i, 0), load + CAPACITY
                if load == 0 and k < len(route) - 1:
                    km, load, at = km + dist(i, 0), CAPACITY, 0
            total += p * (km + dist(at, 0))
        assert expected(route) == pytest.approx(total)

def test_buckets_do_not_change_the_answer():
    import numpy as np
    from ch19_bucket import instance as field, label
    D, a, b, q, u = field(n=25, seed=5)
    near = np.array([sum(1 << int(k) for k in np.argsort(D[j])[:8]) | 1 << j
                     for j in range(len(q))])
    best = [label(D, a, b, q, u, near, 200, s)[0] for s in (1000.0, 50.0, 5.0)]
    assert best == pytest.approx([best[0]] * 3)

def test_limited_memory_never_strengthens():
    from fractions import Fraction
    from ch20_rankone import coefficient
    rng = random.Random(4)
    p = {1: Fraction(2, 3), 2: Fraction(1, 3), 3: Fraction(1, 3),
         4: Fraction(1, 3)}
    for _ in range(3000):
        r = [rng.randint(1, 9) for _ in range(rng.randint(1, 10))]
        memory = {1, 2, 3, 4} | {k for k in range(5, 10) if rng.random() < .5}
        assert coefficient(r, p, memory) <= coefficient(r, p)

# [files]
def test_published_solution():
    from ch30_bench import read_vrp, read_sol, matrix, cost, valid
    xy, q, capacity, _ = read_vrp("data/X-n101-k25.vrp")
    plan, stated = read_sol("data/X-n101-k25.sol")
    assert valid(plan, q, capacity) and cost(matrix(xy), plan) == stated

def test_reader_agrees_with_vrplib():
    vrplib = pytest.importorskip("vrplib")
    from ch30_bench import read_vrp, matrix
    xy, q, capacity, _ = read_vrp("data/X-n101-k25.vrp")
    other = vrplib.read_instance("data/X-n101-k25.vrp")
    assert list(other["demand"]) == q and other["capacity"] == capacity
    d = (other["edge_weight"] + 0.5).astype(int)
    assert (d == matrix(xy)).all()

def test_street_distances():
    """never shorter than the straight line; triangle inequality"""
    from ch30_map import matrices
    road, line = matrices()
    n = range(len(road))
    assert all(road[i][j] >= line[i][j] - 1 for i in n for j in n)
    assert all(road[i][j] <= road[i][k] + road[k][j] + 2
               for i in n for j in n for k in n)

# [certificates]
@pytest.mark.parametrize("seed", [5, 8])
def test_certificate(seed):
    from ch22_check import examine
    with open(f"proofs/{seed}.json") as f:
        km, z, lowest, routes, status, best = examine(json.load(f))
    assert z <= km + 1e-6 and lowest > -1e-7
    assert status == "Infeasible" or best >= km - 1e-5

def test_wrong_certificate_is_rejected():
    from ch22_check import examine
    with open("proofs/5.json") as f:
        proof = json.load(f)
    proof["plan"] = proof["plan"][1:]            # a forgotten route
    with pytest.raises(AssertionError):
        examine(proof)

@pytest.mark.slow
@pytest.mark.parametrize("seed", [1, 2, 3, 4, 6, 7, 9, 10])
def test_other_certificates(seed):
    test_certificate(seed)

# [four]
def test_four_shops_three_ways():
    """column generation, a cut, a triple and a branch on the small map"""
    from ch17_four import generate
    start = [(1,), (2,), (3,), (4,)]
    everything = lambda s: True
    value = lambda cuts, ok=everything: generate(
        [s for s in start if ok(s)], cuts, ok)[0]
    assert value([]) == pytest.approx(30)
    assert value([(lambda s: 1, 2)]) == pytest.approx(32)
    odd = (lambda s: -(len({1, 2, 4} & set(s)) // 2), -1)
    assert value([odd]) == pytest.approx(32)
    assert value([], lambda s: not {1, 2} <= set(s)) == pytest.approx(32)
