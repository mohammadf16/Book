# [main]
from ch04_simplex import simplex

A, c = [[1, 1], [2, 3], [0, 1]], [4, 5]
for hours in range(18, 31, 2):
    value, x, price = simplex(c, A, [10, hours, 6])
    print(f"hours {hours}: value {str(value):>3}  plan {x[0]}, {x[1]}  "
          f"price of one hour {price[1]}")
# [/main]
