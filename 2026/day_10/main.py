import heapq
import math
import random
import utils

filename = "input.txt"
# filename = "input-test.txt"
raw = open(filename, encoding="utf-8").read().strip()

# Regions are separated by empty lines.
regions = [block.splitlines() for block in raw.split("\n\n")]


def split_region(rows):
    """Split a region at its full-height wall columns into one board per robot.

    Each piece keeps the wall columns on both sides, and is returned as a
    dict_board.
    """
    width = len(rows[0])
    walls = [j for j in range(width) if all(row[j] == "#" for row in rows)]
    boards = []
    for left, right in zip(walls, walls[1:]):
        if right - left > 1:
            piece = [row[left : right + 1] for row in rows]
            boards.append(utils.get_dict_board(piece))
    return boards


def get_num_move(board):
    """Fewest moves for the one robot on this board to reach the shelter."""
    start = [p for p, v in board.items() if v == "@"][0]
    queue = [(0, start)]
    visited = {start}
    while len(queue) > 0:
        moves, pos = heapq.heappop(queue)
        if board[pos] == "S":
            return moves
        for neighbor in utils.get_neighbors(pos, num_dirs=4):
            if neighbor in board and board[neighbor] != "#" and neighbor not in visited:
                heapq.heappush(queue, (moves + 1, neighbor))
                visited.add(neighbor)
    raise ValueError("No path to shelter")


region_totals = []
for i, rows in enumerate(regions):
    boards = split_region(rows)
    total = sum(get_num_move(board) for board in boards)
    print(f"region {i + 1} out of {len(regions)}: {len(boards)} robots, {total} moves")
    region_totals.append(total)

print("Part 1:", math.prod(region_totals))


def print_robots(board, robots):
    """Print the board with robots at the given positions (original @s removed)."""
    robots = set(robots)
    max_i = max(p[0] for p in board)
    max_j = max(p[1] for p in board)
    for i in range(max_i + 1):
        row = ""
        for j in range(max_j + 1):
            if (i, j) in robots:
                row += "@"
            elif board[(i, j)] == "@":
                row += "."
            else:
                row += board[(i, j)]
        print("   ", row)


def get_shelter_dist(board):
    """BFS out from every shelter at once: each cell's distance to its shelter.

    Walls keep each compartment separate, so a cell only ever gets the distance
    to the shelter in its own compartment. Same distance as part 1.
    """
    dist = {p: 0 for p, v in board.items() if v == "S"}
    queue = list(dist)
    while queue:
        next_queue = []
        for pos in queue:
            for nb in utils.get_neighbors(pos, num_dirs=4):
                if nb in board and board[nb] != "#" and nb not in dist:
                    dist[nb] = dist[pos] + 1
                    next_queue.append(nb)
        queue = next_queue
    return dist


def get_num_broadcast(board):
    """Fewest broadcast instructions until every robot is on a shelter.

    State is the tuple of all robot positions. Each instruction moves every
    robot one step in the same direction, unless that robot would hit a wall.

    A*: priority = moves so far + h, where h = max over robots of the robot's
    shortest-path distance to its shelter. One instruction moves each robot at
    most one step, so at least h more instructions are needed (never overestimates).
    """
    dist = get_shelter_dist(board)

    def h(robots):
        return max(dist[r] for r in robots)

    start = tuple(sorted(p for p, v in board.items() if v == "@"))
    queue = [(h(start), 0, start)]
    best_moves = {start: 0}
    num_popped = 0
    while len(queue) > 0:
        f, moves, robots = heapq.heappop(queue)
        # Stale entry: already found a shorter way to this configuration.
        if moves > best_moves[robots]:
            continue

        num_popped += 1
        if num_popped % 100_000 == 0:
            print(f"  popped {num_popped:_}, moves {moves}, f {f}, queue {len(queue):_}")
            # Debug: draw one random configuration from the queue.
            _, sample_moves, sample_robots = random.choice(queue)
            print(f"  sample queued state (moves {sample_moves}):")
            print_robots(board, sample_robots)

        if all(board[r] == "S" for r in robots):
            return moves

        for d in utils.DIRS4:
            new_robots = []
            for r in robots:
                new_r = utils.move_to_dir(r, d)
                # Robot stays put if it can't move that way.
                if new_r not in board or board[new_r] == "#":
                    new_r = r
                new_robots.append(new_r)
            new_robots = tuple(new_robots)
            new_moves = moves + 1
            if new_moves < best_moves.get(new_robots, float("inf")):
                best_moves[new_robots] = new_moves
                heapq.heappush(queue, (new_moves + h(new_robots), new_moves, new_robots))
    raise ValueError("No way to get every robot to a shelter")


region_totals = []
for i, rows in enumerate(regions):
    board = utils.get_dict_board(rows)
    total = get_num_broadcast(board)
    print(f"region {i + 1} out of {len(regions)}: {total} instructions")
    region_totals.append(total)

print("Part 2:", math.prod(region_totals))
