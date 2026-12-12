import utils

filename = "input.txt"
# filename = "input-test.txt"
lines = open(filename, encoding="utf-8").read().splitlines()


def count_squares(dict_board, step, verbose=True):
    """Same search as Part 1, but walking the board with a custom step.

    step = (dx, dy) is the walk along one side; the other side walks the
    same step turned 90 degrees, i.e. (-dy, dx). Part 1 is step = (1, 0),
    which makes the other side (0, 1).
    """
    dx, dy = step
    dx2, dy2 = -dy, dx
    n = max(max(p[0] for p in dict_board), max(p[1] for p in dict_board)) + 1

    num_squares = 0
    # Square of size s has corners s - 1 steps apart.
    for size in range(2, n + 1):
        k = size - 1
        if verbose:
            print(f"size {size} out of {n}")
        # A rotated walk can start anywhere, so try every cell as the first
        # corner and skip (not stop) when a corner lands off the board.
        for (x, y) in dict_board:
            corners = [
                (x, y),
                (x + k * dx, y + k * dy),
                (x + k * dx2, y + k * dy2),
                (x + k * (dx + dx2), y + k * (dy + dy2)),
            ]
            if not all(c in dict_board for c in corners):
                continue
            if all(dict_board[c] == "#" for c in corners):
                num_squares += 1
    return num_squares


dict_board = utils.get_dict_board(lines)
print("Part 1:", count_squares(dict_board, (1, 0)))


def dist2(p, q):
    """Squared distance (no sqrt, so it stays a whole number)."""
    return (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2


# All "#" positions.
hashes = sorted(p for p, v in dict_board.items() if v == "#")

# Precompute pairwise squared distances as a lookup, both orders.
dict_dist = {}
for p in hashes:
    for q in hashes:
        if p != q:
            dict_dist[(p, q)] = dist2(p, q)


def is_isosceles_right(p1, p2, p3):
    """Two equal sides x and a third side sqrt(2 x^2), i.e. x, x, 2x squared."""
    d = sorted([dict_dist[(p1, p2)], dict_dist[(p1, p3)], dict_dist[(p2, p3)]])
    return d[0] > 0 and d[0] == d[1] and d[2] == 2 * d[0]


def is_square(p1, p2, p3, p4):
    """Four equal sides s and two equal diagonals 2s (squared)."""
    pts = [p1, p2, p3, p4]
    d = sorted(
        dict_dist[(pts[i], pts[j])] for i in range(4) for j in range(i + 1, 4)
    )
    s = d[0]
    return s > 0 and d[0] == d[1] == d[2] == d[3] and d[4] == d[5] == 2 * s


# Quadruple loop over "#" positions with i < j < k < l, so each set of four
# points is only looked at once.
num_squares = 0
n = len(hashes)
for i in range(n):
    print(f"point {i + 1} out of {n}")
    for j in range(i + 1, n):
        for k in range(j + 1, n):
            # With three points we can already check the triangle.
            if not is_isosceles_right(hashes[i], hashes[j], hashes[k]):
                continue
            for l in range(k + 1, n):
                if is_square(hashes[i], hashes[j], hashes[k], hashes[l]):
                    num_squares += 1

# This took about 10 min
print("Part 2:", num_squares)
