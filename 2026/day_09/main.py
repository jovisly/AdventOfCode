import heapq
import itertools
from collections import deque

import utils

filename = "input.txt"
# filename = "input-test.txt"  # 290521
# filename = "input-test2.txt"  # 50104
# filename = "input-test3.txt"  # 1853455
lines = open(filename, encoding="utf-8").read().splitlines()

board = utils.get_dict_board(lines)

# Which directions each trace connects to.
SHAPES = {
    "|": {"U", "D"},
    "-": {"L", "R"},
    "F": {"D", "R"},
    "7": {"D", "L"},
    "L": {"U", "R"},
    "J": {"U", "L"},
}
COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
OPPOSITE = {"U": "D", "D": "U", "L": "R", "R": "L"}


def get_candidates(board, pos):
    """Shapes a damaged cell could be, given its four neighbors.

    For each direction, the neighbor says:
    - off the board or "#": no connection that way
    - a known trace: connection only if that trace points back at us
    - another damaged ".": unknown, so no constraint
    """
    candidates = []
    for shape, dirs in SHAPES.items():
        fits = True
        for d in utils.DIRS4:
            neighbor = board.get(utils.move_to_dir(pos, d))
            if neighbor == ".":
                continue
            if neighbor is None or neighbor == "#":
                must_connect = False
            else:
                must_connect = OPPOSITE[d] in SHAPES[neighbor]
            if (d in dirs) != must_connect:
                fits = False
                break
        if fits:
            candidates.append(shape)
    return candidates


def resolve(board):
    """Keep resolving damaged cells until a full pass resolves nothing."""
    changed = True
    while changed:
        changed = False
        for pos, val in board.items():
            if val != ".":
                continue
            candidates = get_candidates(board, pos)
            assert candidates, f"no shape fits at {pos}"
            if len(candidates) == 1:
                board[pos] = candidates[0]
                changed = True
    return board


def get_print_time(board):
    """Base time x position factor; factor = 1 + rows above + 1000 x columns left."""
    total = 0
    for (row, col), val in board.items():
        if val in COST:
            total += COST[val] * (1 + row + 1000 * col)
    return total


print("Part 1:")
board = resolve(board)
# utils.viz_board(board)
print(get_print_time(board))


print("Part 2:")


def get_options(board, pos, entry_side):
    """Shapes the cell at pos can take, entering it from entry_side."""
    val = board.get(pos)
    if val in SHAPES:
        # Known trace: only works if it opens toward the side we came in from.
        return [val] if entry_side in SHAPES[val] else []
    # Damaged: part 1's candidates, limited to ones that open toward entry_side.
    return [shape for shape in get_candidates(board, pos) if entry_side in SHAPES[shape]]


def propagate(board, changed_pos):
    """Part 1's resolve after a choice, updating board in place.

    Same rule as resolve (a damaged cell with exactly one fitting shape gets it),
    but only re-checks cells next to ones that just changed, since nothing else
    can be affected. Returns False if some damaged cell ends up with no shape
    that fits, i.e. the choice is a dead end.
    """
    to_check = deque(utils.get_neighbors(changed_pos))
    while to_check:
        pos = to_check.popleft()
        if board.get(pos) != ".":
            continue
        candidates = get_candidates(board, pos)
        if not candidates:
            return False
        if len(candidates) == 1:
            board[pos] = candidates[0]
            to_check.extend(utils.get_neighbors(pos))
    return True


START = (0, 0)
PROGRESS_EVERY = 1_000


def walk(board, visited, pos, move_dir, steps):
    """Follow known traces until the next damaged cell, the start, or a dead end.

    Known traces only have one way out, so no heap pushes needed here.
    Adds walked cells to visited (caller passes its own copy).
    Returns (status, pos, move_dir, steps), status in "choice", "start", "dead".
    """
    while True:
        if pos == START:
            return "start", pos, move_dir, steps
        val = board.get(pos)
        if val is None or val == "#" or pos in visited:
            return "dead", pos, move_dir, steps
        if val == ".":
            return "choice", pos, move_dir, steps
        entry_side = OPPOSITE[move_dir]
        if entry_side not in SHAPES[val]:
            return "dead", pos, move_dir, steps
        visited.add(pos)
        steps += 1
        (exit_dir,) = SHAPES[val] - {entry_side}
        pos = utils.move_to_dir(pos, exit_dir)
        move_dir = exit_dir


def can_open(board, pos, d):
    """Could the cell at pos still connect in direction d?"""
    val = board.get(pos)
    if val == ".":
        return True
    if val in SHAPES:
        return d in SHAPES[val]
    return False


def all_reachable(board, visited, head, num_unvisited):
    """BFS from the walker's head over unvisited cells, only along links that
    could still exist (both sides can open toward each other).

    Every unvisited non-# cell must be reachable, and so must the start
    (the loop has to get back there).
    """
    seen = {head}
    reached_start = False
    to_visit = deque([head])
    while to_visit:
        pos = to_visit.popleft()
        for d in utils.DIRS4:
            if not can_open(board, pos, d):
                continue
            nb = utils.move_to_dir(pos, d)
            if nb == START:
                if can_open(board, nb, OPPOSITE[d]):
                    reached_start = True
                continue
            if nb in seen or nb in visited:
                continue
            if not can_open(board, nb, OPPOSITE[d]):
                continue
            seen.add(nb)
            to_visit.append(nb)
    return reached_start and len(seen) == num_unvisited


def find_loop(board):
    """Walk one loop from the top-left F, forking at damaged cells.

    Between damaged cells the walk follows known traces without touching the heap.
    After each choice: propagate part 1's rule (drop if some cell has no shape
    left), then walk to the next damaged cell and check that every unvisited cell
    is still reachable from there (drop if not).
    Longest path first (heapq on -steps). Done when we step back into the start
    having visited every non-# cell.
    """
    assert board[START] == "F", f"top-left is {board[START]!r}, not F"
    num_cells = sum(1 for val in board.values() if val != "#")
    num_damaged = sum(1 for val in board.values() if val == ".")
    print(f"cells to visit: {num_cells}, damaged left after part 1: {num_damaged}")

    counter = itertools.count()
    queue = []
    num_pops = 0
    max_steps = 0
    pruned = {"propagate": 0, "walk": 0, "reach": 0}

    def advance(cur_board, visited, pos, move_dir, steps):
        """Walk to the next choice; returns the finished board, or pushes / prunes."""
        status, pos, move_dir, steps = walk(cur_board, visited, pos, move_dir, steps)
        if status == "start":
            if steps == num_cells and move_dir == "U":
                return cur_board
            pruned["walk"] += 1
            return None
        if status == "dead":
            pruned["walk"] += 1
            return None
        if not all_reachable(cur_board, visited, pos, num_cells - steps):
            pruned["reach"] += 1
            return None
        heapq.heappush(queue, (-steps, next(counter), pos, move_dir, cur_board, visited))
        return None

    # F connects R and D. Leave to the right; the loop has to come back from below,
    # i.e. by moving up into the start.
    done = advance(board, {START}, utils.move_to_dir(START, "R"), "R", 1)
    if done:
        return done

    while queue:
        neg_steps, _, pos, move_dir, cur_board, visited = heapq.heappop(queue)
        steps = -neg_steps

        num_pops += 1
        max_steps = max(max_steps, steps)
        if num_pops % PROGRESS_EVERY == 0:
            damaged_left = sum(1 for val in cur_board.values() if val == ".")
            print(
                f"pops: {num_pops:,}  queue: {len(queue):,}  "
                f"steps: {steps}/{num_cells}  max steps: {max_steps}  "
                f"damaged left: {damaged_left}/{num_damaged}  pruned: {pruned}"
            )

        # pos is a damaged cell: try each shape that fits.
        entry_side = OPPOSITE[move_dir]
        for shape in get_options(cur_board, pos, entry_side):
            (exit_dir,) = SHAPES[shape] - {entry_side}
            new_board = dict(cur_board)
            new_board[pos] = shape
            if not propagate(new_board, pos):
                pruned["propagate"] += 1
                continue
            done = advance(
                new_board,
                visited | {pos},
                utils.move_to_dir(pos, exit_dir),
                exit_dir,
                steps + 1,
            )
            if done:
                return done
    return None


full_board = find_loop(board)
assert full_board is not None, "no loop found"
# utils.viz_board(full_board)
print(get_print_time(full_board))
