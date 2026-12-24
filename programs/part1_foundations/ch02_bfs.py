# [main]
from collections import deque

def bfs(adj, start):
    level, parent, queue = {start: 0}, {start: None}, deque([start])
    while queue:
        v = queue.popleft()
        for w in adj[v]:
            if w not in level:                 # first time we see w
                level[w], parent[w] = level[v] + 1, v
                queue.append(w)
    return level, parent

adj = {"A": "BDF", "B": "ACDE", "C": "BF", "D": "ABE",
       "E": "BDF", "F": "ACE"}
level, parent = bfs(adj, "A")
print(level)
print("connected:", len(level) == len(adj))
# [/main]
