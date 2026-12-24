# [main]
import random
import highspy

rng = random.Random(7)
n, k = 24, 9                                   # orders, identical trucks
size = [rng.randint(18, 60) for _ in range(n)]
fee = [[rng.randint(20, 99) for _ in range(k)] for _ in range(n)]

h = highspy.Highs()
h.setOptionValue("log_file", "")
h.setOptionValue("threads", 1)
x = [[h.addBinary(obj=fee[i][j]) for j in range(k)] for i in range(n)]
y = [h.addBinary(obj=300) for _ in range(k)]
for i in range(n):
    h.addConstr(sum(x[i]) == 1)                # every order on one truck
for j in range(k):
    h.addConstr(sum(size[i] * x[i][j] for i in range(n)) <= 130 * y[j])
h.minimize()
# [/main]
