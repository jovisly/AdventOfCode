import utils

filename = "input.txt"
# filename = "input-test.txt"
lines = open(filename, encoding="utf-8").read().splitlines()


def run(lines, acc):
    """Run each instruction once, top to bottom, and return the final acc."""
    for line in lines:
        if not line.strip():
            continue

        # Optional condition: "... if acc < Y" or "... if acc > Y".
        if " if " in line:
            instruction, condition = line.split(" if ")
            _, op, y = condition.split()
            y = int(y)
            if op == "<" and not acc < y:
                continue
            if op == ">" and not acc > y:
                continue
        else:
            instruction = line

        # Two forms: "acc = acc + X" or "acc = X - acc".
        rhs = instruction.split(" = ")[1].split()
        if rhs[0] == "acc" and rhs[1] == "+":
            acc = acc + int(rhs[2])
        elif rhs[1] == "-" and rhs[2] == "acc":
            acc = int(rhs[0]) - acc
        else:
            raise ValueError(f"Unknown instruction: {line}")
    return acc


print("Part 1:", run(lines, 2026))


from z3 import If, Int, Solver, sat


def run_z3(lines, acc):
    """Same as run(), but acc is a z3 expression instead of a number.

    A condition can't be checked yet (acc is unknown), so each conditional
    line becomes If(condition, new value, old value).
    """
    for line in lines:
        if not line.strip():
            continue

        if " if " in line:
            instruction, condition = line.split(" if ")
            _, op, y = condition.split()
            y = int(y)
            if op == "<":
                cond = acc < y
            elif op == ">":
                cond = acc > y
            else:
                raise ValueError(f"Unknown condition: {line}")
        else:
            instruction = line
            cond = None

        rhs = instruction.split(" = ")[1].split()
        if rhs[0] == "acc" and rhs[1] == "+":
            new_acc = acc + int(rhs[2])
        elif rhs[1] == "-" and rhs[2] == "acc":
            new_acc = int(rhs[0]) - acc
        else:
            raise ValueError(f"Unknown instruction: {line}")

        acc = new_acc if cond is None else If(cond, new_acc, acc)
    return acc


x = Int("x")
s = Solver()
s.add(run_z3(lines, x) == 2026)

solutions = []
while s.check() == sat:
    v = s.model()[x].as_long()
    solutions.append(v)
    if len(solutions) % 100 == 0:
        print(f"found {len(solutions)} so far")
    # Rule out this one and solve again.
    s.add(x != v)

print("Part 2:", len(solutions))
