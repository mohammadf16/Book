# [main]
from fractions import Fraction

def simplex(c, A, b, show=False):
    """max c x,  A x <= b,  x >= 0,  with b >= 0"""
    m, n = len(A), len(c)
    T = [[Fraction(v) for v in A[i]]
         + [Fraction(int(i == j)) for j in range(m)]
         + [Fraction(b[i])] for i in range(m)]
    z = [Fraction(-v) for v in c] + [Fraction(0)] * (m + 1)
    basis, stalled = [n + i for i in range(m)], False
    while True:
        if show:
            for row, name in zip(T + [z], basis + ["z"]):
                print(name, *[f"{str(v):>5}" for v in row])
            print()
        enter = min(range(n + m), key=lambda j: z[j])
        if z[enter] >= 0:
            break                              # optimal
        if stalled:                            # Bland: no cycling
            enter = next(j for j in range(n + m) if z[j] < 0)
        rows = [i for i in range(m) if T[i][enter] > 0]
        if not rows:
            raise ValueError("unbounded")
        leave = min(rows, key=lambda i: (T[i][-1] / T[i][enter], basis[i]))
        stalled = T[leave][-1] == 0            # degenerate step ahead
        p = T[leave][enter]
        T[leave] = [v / p for v in T[leave]]
        for row in T[:leave] + T[leave + 1:] + [z]:
            f = row[enter]
            row[:] = [a - f * q for a, q in zip(row, T[leave])]
        basis[leave] = enter
    x = [Fraction(0)] * (n + m)
    for i, j in enumerate(basis):
        x[j] = T[i][-1]
    return z[-1], x[:n], z[n:n + m]     # value, solution, prices

if __name__ == "__main__":
    A, b, c = [[1, 1], [2, 3], [0, 1]], [10, 24, 6], [4, 5]
    value, x, dual = simplex(c, A, b, show=True)
    print("value", value, "x", *x, "dual", *dual)
# [/main]
