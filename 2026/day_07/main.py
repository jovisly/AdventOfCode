import re

import z3

import utils

filename = "input.txt"
# filename = "input-test.txt"
lines = open(filename, encoding="utf-8").read().splitlines()


def parse(line):
    m = re.fullmatch(r"(\w+) is at (-?\d+),(-?\d+)", line)
    if m:
        return ("at", m[1], (int(m[2]), int(m[3])))
    m = re.fullmatch(r"(\w+) is ([+-]\d+),([+-]\d+) from (\w+)", line)
    if m:
        return ("from", m[1], (int(m[2]), int(m[3])), m[4])
    m = re.fullmatch(r"(\w+) is between (\w+) and (\w+)", line)
    if m:
        return ("between", m[1], m[2], m[3])
    raise ValueError(f"Unknown statement: {line}")


statements = [parse(line) for line in lines]
dict_pos = {}

# First pass: "is at" statements.
remaining = []
for statement in statements:
    if statement[0] == "at":
        _, node, pos = statement
        dict_pos[node] = pos
    else:
        remaining.append(statement)

# Keep passing over the rest until everything is resolved or we can't resolve anymore.
while remaining:
    still_remaining = []
    for statement in remaining:
        if statement[0] == "from":
            _, node, (dx, dy), other = statement
            if other in dict_pos:
                # node = other + d
                x, y = dict_pos[other]
                dict_pos[node] = (x + dx, y + dy)
            elif node in dict_pos:
                # other = node - d
                x, y = dict_pos[node]
                dict_pos[other] = (x - dx, y - dy)
            else:
                still_remaining.append(statement)
        elif statement[0] == "between":
            _, node, a, b = statement
            if a in dict_pos and b in dict_pos:
                # node = (a + b) / 2
                (x1, y1), (x2, y2) = dict_pos[a], dict_pos[b]
                dict_pos[node] = ((x1 + x2) / 2, (y1 + y2) / 2)
            elif node in dict_pos and a in dict_pos:
                # b = 2 * node - a
                (xn, yn), (x1, y1) = dict_pos[node], dict_pos[a]
                dict_pos[b] = (2 * xn - x1, 2 * yn - y1)
            elif node in dict_pos and b in dict_pos:
                # a = 2 * node - b
                (xn, yn), (x2, y2) = dict_pos[node], dict_pos[b]
                dict_pos[a] = (2 * xn - x2, 2 * yn - y2)
            else:
                still_remaining.append(statement)

    if len(still_remaining) == len(remaining):
        break
    remaining = still_remaining


print("Part 1:")
print(dict_pos["SHOVEL"])

print("STILL REMAINING:", len(still_remaining))
# Part 2 cannot be solved like part 1 because we now have system of equations.

print("Part 2:")
print(dict_pos.get("X"))


# z3: every statement becomes a constraint on (x, y) variables per node.
def solve_z3(statements, targets):
    solver = z3.Solver()
    pos = {}

    def get_var(node):
        if node not in pos:
            pos[node] = (z3.Real(f"{node}_x"), z3.Real(f"{node}_y"))
        return pos[node]

    for statement in statements:
        if statement[0] == "at":
            _, node, (x, y) = statement
            nx, ny = get_var(node)
            solver.add(nx == x, ny == y)
        elif statement[0] == "from":
            _, node, (dx, dy), other = statement
            nx, ny = get_var(node)
            ox, oy = get_var(other)
            solver.add(nx == ox + dx, ny == oy + dy)
        elif statement[0] == "between":
            _, node, a, b = statement
            nx, ny = get_var(node)
            ax, ay = get_var(a)
            bx, by = get_var(b)
            solver.add(2 * nx == ax + bx, 2 * ny == ay + by)

    print("Model check:", solver.check())
    m = solver.model()
    for target in targets:
        if target in pos:
            tx, ty = pos[target]
            print(f"{target}: {m[tx]},{m[ty]}")
        else:
            print(f"{target}: not in statements")


print("z3:")
solve_z3(statements, ["SHOVEL", "X"])
