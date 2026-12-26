# [list]
route = [6, 3, 1]                # a list keeps its order
print(route[0], route[-1])       # first and last; counting starts at 0
print(route[1:], route[::-1])    # from place 1 on; reversed
route.append(8)                  # add at the end
print(route, len(route))

total = 0
for c in route:                  # c takes each value in turn
    total = total + c
print("sum", total, sum(route))

for i in range(3):               # 0, 1, 2
    print("place", i, "holds", route[i])
# [dict]
point = (6, 4)                   # a tuple: like a list, but fixed
x, y = point                     # unpack it
seen = {3, 1, 3}                 # a set: no order, no repetition
print(x + y, seen, 5 in seen)

demand = {1: 2, 2: 5, 6: 6}      # a dict: key -> value
demand[4] = 5                    # add or change one entry
print(demand[6], sum(demand.values()))
for customer, load in demand.items():
    if load > 4:
        print("customer", customer, "has a big load:", load)
# [short]
squares = [n * n for n in range(5)]             # list in one line
big = [c for c in demand if demand[c] > 4]      # with a condition
print(squares, big)
pairs = list(zip([0, 6, 3], [6, 3, 0]))         # walk two lists together
print(pairs)
for i, c in enumerate(["a", "b"]):              # place and value
    print(i, c)
