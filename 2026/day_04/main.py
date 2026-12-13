import itertools

import utils

filename = "input.txt"
# filename = "input-test.txt"
lines = open(filename, encoding="utf-8").read().splitlines()


def get_min_length(filled):
    """Smallest k where repeating filled[:k] from position 0 reproduces filled."""
    for k in range(1, len(filled) + 1):
        if all(filled[i] == filled[i % k] for i in range(len(filled))):
            return k
    return len(filled)


def solve(line):
    letters = sorted(set(line) - {"?"})
    # No letters at all, e.g. ??????.
    if not letters:
        return 1

    # Try every substitution of the ?s with letters already in the statement.
    q_positions = [i for i, c in enumerate(line) if c == "?"]
    best = len(line)
    for choice in itertools.product(letters, repeat=len(q_positions)):
        filled = list(line)
        for pos, letter in zip(q_positions, choice):
            filled[pos] = letter
        best = min(best, get_min_length(filled))
    return best


print("Part 1:")
print(sum(solve(line) for line in lines))


print("Part 2:")
filename2 = "input.txt"
# filename2 = "input-test2.txt"
barcode = "".join(open(filename2, encoding="utf-8").read().splitlines())


def has_conflict(barcode, k):
    """Repeat barcode[:k] across the barcode and look for a conflict.

    Position i lines up with window position i % k. A window position must
    take one letter, so every known letter that lines up with it has to agree
    (a ? in the window takes on whatever letter its repeats need).
    """
    window = [None] * k
    for i, c in enumerate(barcode):
        if c == "?":
            continue
        j = i % k
        if window[j] is None:
            window[j] = c
        elif window[j] != c:
            return True
    return False


def solve_long(barcode):
    for k in range(1, len(barcode) + 1):
        if not has_conflict(barcode, k):
            return k
    return len(barcode)


print(solve_long(barcode))
