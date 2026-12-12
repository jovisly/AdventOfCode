import heapq
import utils

filename = "input.txt"
# filename = "input-test.txt"
lines = open(filename, encoding="utf-8").read().splitlines()

# red (r), orange (o), yellow (y), green (g), blue (b), and violet (v)
color_to_val = {
    "r": 0,
    "o": 1,
    "y": 2,
    "g": 3,
    "b": 4,
    "v": 5,
}

# robot starts at r
last = "r"
curr = None
total_d = 0

def calc_dist(last, curr):
    d = color_to_val[curr] - color_to_val[last]
    # print("curr, last, d:" , curr, last, d)
    if d == 0:
        return 6
    if d < 0:
        return 6 + d
    return d



for c in lines[0]:
    curr = c

    # calc dist
    d = calc_dist(last, curr)
    # print(d)
    total_d += d

    last = curr

print("Part 1:", total_d)

# heapq time i guess - given an input we want to find max distance possible
# input can be turned into count dict
# then we can build path - because we build off counts, it's not as much search space

# starting queue is any of the colors available in the input
# each step we track current total dist, prioritize on longest
colors = list(color_to_val.keys())
counts = tuple(lines[0].count(c) for c in colors)

# heapq is a min heap so store negative dist to prioritize longest.
queue = []
visited = set()
for i, c in enumerate(colors):
    if counts[i] > 0:
        new_counts = counts[:i] + (counts[i] - 1,) + counts[i + 1:]
        heapq.heappush(queue, (-calc_dist("r", c), c, new_counts))
        visited.add((c, new_counts))

max_d = 0
while len(queue) > 0:
    neg_d, last, counts = heapq.heappop(queue)
    if sum(counts) == 0:
        # Stop at the first complete path popped. LOL WERKED
        max_d = -neg_d
        break

    for i, c in enumerate(colors):
        if counts[i] > 0:
            new_counts = counts[:i] + (counts[i] - 1,) + counts[i + 1:]
            if (c, new_counts) not in visited:
                heapq.heappush(queue, (neg_d - calc_dist(last, c), c, new_counts))
                visited.add((c, new_counts))

print("Part 2:", max_d)
