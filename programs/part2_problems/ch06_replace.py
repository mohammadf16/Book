# [main]
PRICE = [40, 42, 45, 47, 50]     # new truck at the start of each year
RUN = [6, 9, 14, 21, 30]        # running cost in year of age 1..5
RESALE = [28, 20, 13, 8, 4]     # resale value after 1..5 years

def cost(i, j):                            # buy in year i, sell in year j
    return PRICE[i] + sum(RUN[:j - i]) - RESALE[j - i - 1]

best, buy = [0] + [None] * 5, [None] * 6
for j in range(1, 6):                      # nodes in topological order
    best[j], buy[j] = min((best[i] + cost(i, j), i) for i in range(j))
for i in range(5):
    print("buy", i, [cost(i, j) for j in range(i + 1, 6)])
print(best, buy)
