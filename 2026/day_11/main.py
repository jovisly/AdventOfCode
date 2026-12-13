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


def merge(ranges):
    """Sort and merge ranges that overlap or touch (they're integers, so
    [100, 200] and [201, 300] become [100, 300])."""
    ranges = sorted(r for r in ranges if r[0] <= r[1])
    merged = []
    for lo, hi in ranges:
        if merged and lo <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], hi))
        else:
            merged.append((lo, hi))
    return merged


def keep(r, op, y, want):
    """Part of range r where (acc op y) is want (True/False); None if empty."""
    lo, hi = r
    if op == "<":
        # acc < y  <=>  acc <= y - 1
        if want:
            hi = min(hi, y - 1)
        else:
            lo = max(lo, y)
    else:
        # acc > y  <=>  acc >= y + 1
        if want:
            lo = max(lo, y + 1)
        else:
            hi = min(hi, y)
    return (lo, hi) if lo <= hi else None


def backtrack(lines, target):
    """Go through the lines bottom to top, starting from the final acc,
    tracking ranges of values instead of every value.

    Returns the merged ranges of starting values that end at target.
    """
    ranges = [(target, target)]
    lines = [line for line in lines if line.strip()]
    for k, line in enumerate(reversed(lines)):
        if " if " in line:
            instruction, condition = line.split(" if ")
            _, op, y = condition.split()
            y = int(y)
            if op not in ("<", ">"):
                raise ValueError(f"Unknown condition: {line}")
        else:
            instruction = line
            op = None

        # Undo the operation on a range: given acc after, what was acc before?
        rhs = instruction.split(" = ")[1].split()
        if rhs[0] == "acc" and rhs[1] == "+":
            x = int(rhs[2])
            undo = lambda r: (r[0] - x, r[1] - x)   # after = before + x
        elif rhs[1] == "-" and rhs[2] == "acc":
            x = int(rhs[0])
            undo = lambda r: (x - r[1], x - r[0])   # after = x - before
        else:
            raise ValueError(f"Unknown instruction: {line}")

        new_ranges = []
        for r in ranges:
            if op is None:
                new_ranges.append(undo(r))
                continue
            # Branch 1: condition was false, line did nothing.
            skipped = keep(r, op, y, False)
            if skipped:
                new_ranges.append(skipped)
            # Branch 2: condition was true, line ran.
            ran = keep(undo(r), op, y, True)
            if ran:
                new_ranges.append(ran)
        ranges = merge(new_ranges)
        print(f"line {len(lines) - k} ({k + 1} out of {len(lines)}): {len(ranges)} ranges")
    return ranges


starts = backtrack(lines, 2026)
print("Part 2:", sum(hi - lo + 1 for lo, hi in starts))
