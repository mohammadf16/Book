"""How fast does the pool grow with the gap?"""
import numpy as np
from ch16_qroute import BEST
from ch18_label import neighbours
from ch20_cuts import start, tighten
from ch22_enum import pool
from race import instance

# [main]
if __name__ == "__main__":
    print(" n    bound " + "".join(f"  gap {g:3d}" for g in range(3, 22, 3)))
    for s in (1, 3, 9):
        _, q, D = instance(s)
        q, D = np.array(q), np.array(D)
        m = start(D, q, near := neighbours(D, 8))
        z, u, C, triples, _ = tighten(m, near, BEST[s - 1] - 0.5)
        line = f"{s:2d} {z:8.2f} "
        for gap in range(3, 22, 3):
            try:
                count = len(pool(C, D, q, u, triples, gap)[0])
            except AssertionError:             # more than CAP labels
                break
            line += f"{count:9d}"
        print(line, flush=True)
