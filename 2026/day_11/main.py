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


def backtrack(lines, target):
    """Go through the lines bottom to top, starting from the final acc.

    Returns the set of starting values that end at target.
    """
    values = {target}
    lines = [line for line in lines if line.strip()]
    for k, line in enumerate(reversed(lines)):
        if " if " in line:
            instruction, condition = line.split(" if ")
            _, op, y = condition.split()
            y = int(y)
            if op == "<":
                cond = lambda a: a < y
            elif op == ">":
                cond = lambda a: a > y
            else:
                raise ValueError(f"Unknown condition: {line}")
        else:
            instruction = line
            cond = None

        # Undo the operation: given acc after, what was acc before?
        rhs = instruction.split(" = ")[1].split()
        if rhs[0] == "acc" and rhs[1] == "+":
            x = int(rhs[2])
            undo = lambda after: after - x   # after = before + x
        elif rhs[1] == "-" and rhs[2] == "acc":
            x = int(rhs[0])
            undo = lambda after: x - after   # after = x - before
        else:
            raise ValueError(f"Unknown instruction: {line}")

        new_values = set()
        for after in values:
            if cond is None:
                new_values.add(undo(after))
                continue
            # Branch 1: condition was false, line did nothing.
            if not cond(after):
                new_values.add(after)
            # Branch 2: condition was true, line ran.
            before = undo(after)
            if cond(before):
                new_values.add(before)
        values = new_values
        print(f"line {len(lines) - k} ({k + 1} out of {len(lines)}): {len(values)} values")
    return values


starts = backtrack(lines, 2026)
print("Part 2:", len(starts))
