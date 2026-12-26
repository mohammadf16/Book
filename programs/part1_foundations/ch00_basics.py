# a line that starts with # is a note for people; Python skips it
name = "Sepidar"                 # text
trucks = 3                       # whole number
km = 42.5                        # number with a decimal part
cost = trucks * 150 + 4 * km     # arithmetic: + - * /
print(name, "pays", cost)

print(17 // 5, 17 % 5)           # quotient and remainder
print(2 ** 10)                   # power
print(7 / 2, round(7 / 2 + 0.2)) # division, rounding

load, capacity = 12, 10          # two values at once
if load > capacity:
    print("too heavy by", load - capacity)
elif load == capacity:           # == asks, = stores
    print("exactly full")
else:
    print("fits")
