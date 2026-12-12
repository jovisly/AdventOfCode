import utils
from collections import defaultdict


filename = "input.txt"
# filename = "input-test.txt"
lines = open(filename, encoding="utf-8").read().splitlines()

dict_counts = defaultdict(int)
for line in lines:
    n = int(line)
    dict_counts[n] += 1


# Sort for top 3 keys then return multiple.
top3 = sorted(dict_counts, key=dict_counts.get, reverse=True)[:3]
print("Part 1:", top3[0] * top3[1] * top3[2])


bot3 = sorted(dict_counts, key=dict_counts.get, reverse=False)[:3]
print("Part 2:", bot3[0] * bot3[1] * bot3[2])
