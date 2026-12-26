"""Does the load fit, in the order of the route? Weight on the axles."""
from itertools import permutations, product

# [pack]
WIDTH, LENGTH = 5, 8                 # floor of the van, in half metres

def pack(route, items, door=True):
    """items[c] = list of (w, l). Places boxes one by one, last customer
    first, at every whole-number place. Returns {box: place}."""
    todo = [(c, k, box) for c in reversed(route)
            for k, box in enumerate(items[c])]

    def clear(x, y, w, l, placed):
        """no overlap, and nothing of a later stop between box and door"""
        for (c, _), (a, b, u, v) in placed.items():
            side = x < a + u and a < x + w
            if side and y < b + v and b < y + l:
                return False
            if door and side and b >= y + l:     # it would block the exit
                return False
        return True

    def put(n, placed):
        if n == len(todo):
            return placed
        c, k, (w, l) = todo[n]
        for y, x in product(range(LENGTH), range(WIDTH)):
            for u, v in {(w, l), (l, w)}:        # the box may be turned
                if x + u <= WIDTH and y + v <= LENGTH \
                        and clear(x, y, u, v, placed):
                    done = put(n + 1, {**placed, (c, k): (x, y, u, v)})
                    if done:
                        return done
        return None
    return put(0, {})
# [/pack]

# [axle]
BASE, BODY = 4.0, 1.0       # metres: between axles; front axle to body
EMPTY = 2600, 1900          # kg on the front and rear axle, empty
LIMIT = 3400, 8000

def axles(loads):
    """loads: (kg, metres from the front wall of the body)"""
    rear = sum(kg * (BODY + x) / BASE for kg, x in loads)
    front = sum(kg for kg, _ in loads) - rear
    return round(EMPTY[0] + front), round(EMPTY[1] + rear)
# [/axle]

if __name__ == "__main__":
    items = {"A": [(3, 5)], "B": [(2, 4)], "C": [(2, 2), (2, 5)]}
    print("floor", WIDTH * LENGTH, "used",
          sum(w * l for boxes in items.values() for w, l in boxes))
    for route in map("".join, permutations("ABC")):
        print(route, " side doors:", bool(pack(route, items, False)),
              "  rear door only:", bool(pack(route, items)))
    for (who, k), place in pack("CAB", items).items():
        print("   box", who, "at x, y =", place[:2], "size", place[2:])
    even = [(1000, .5), (1000, 1.7), (1000, 2.9), (1000, 4.1)]
    print("limits of the axles:", LIMIT)
    for text, load in (("four pallets ", even), ("rear two gone", even[:2]),
                       ("front two gone", even[2:])):
        print(text, axles(load))
