"""Read the text format of Solomon and of Gehring and Homberger."""
from math import hypot

# [main]
def read(file):
    """rows: number, x, y, demand, ready, due, service"""
    numbers = []
    for line in open(file):
        try:
            numbers.append([float(x) for x in line.split()])
        except ValueError:
            pass                                 # a line of words
    numbers = [r for r in numbers if r]
    vans, Q = map(int, numbers[0])
    return vans, Q, [r for r in numbers[1:] if len(r) == 7]

def schedule(route, rows, d):
    """length of a route and the waiting time, or None if it is late"""
    km, clock, wait, load = 0, 0.0, 0.0, 0
    for a, b in zip([0] + route, route + [0]):
        km += d(rows[a], rows[b])
        clock += (rows[a][6] if a else 0) + d(rows[a], rows[b])
        wait += max(0, rows[b][4] - clock)
        clock = max(clock, rows[b][4])
        if clock > rows[b][5] + 1e-9:
            return None
    return km, wait

def euclid(a, b):                                # double precision
    return hypot(a[1] - b[1], a[2] - b[2])

def tenth(a, b):                                 # cut after one decimal
    return int(10 * euclid(a, b) + 1e-9) / 10

if __name__ == "__main__":
    vans, Q, rows = read("data/sepidar.txt")
    print("vans", vans, "capacity", Q, "customers", len(rows) - 1)
    for route in ([6, 3, 1], [5, 7, 8], [2, 4], [1, 3, 6]):
        load = sum(rows[i][3] for i in route)
        for name, d in (("double", euclid), ("one decimal", tenth)):
            r = schedule(route, rows, d)
            text = "late" if r is None else \
                f"length {r[0]:.4f}  waiting {r[1]:.1f}"
            print(route, "load", int(load), f"{name:12s}", text)
