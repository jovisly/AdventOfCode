# Tricky due to sheer size but then sheer size also forces simplifying the representation.
# Day 9 still feels most difficult.
import heapq
import re
import time
from collections import deque

import utils

filename = "input.txt"
# filename = "input-test.txt"  # 0 expansions: 40, 8 expansions: 19472200
text = open(filename, encoding="utf-8").read()

# Part 1 - basic idea is track what pos can reach which pos for each room. Each
# room has two maps - we will call them "Letters Map" and "Cells Map"
# Letters Map (grid of room names) vs Cells Map (grid of # and .)
rooms = {}
for name, body in re.findall(r'Room "(.)":\n\n(.*?)(?=\nRoom "|\Z)', text, re.S):
    letters_map, cells_map = body.strip().split("\n\n")
    rooms[name] = (letters_map.splitlines(), cells_map.splitlines())

SIZE = len(rooms["T"][0])
assert all(len(l) == SIZE and len(c) == SIZE for l, c in rooms.values())

# Level 0 = a room's Cells Map on its own (SIZE x SIZE cells).
# Level k+1 = a room's Letters Map, with each letter as that room's level-k block.
# So "n expansions, then convert to cells" is room T at level n + 1.
#
# A block only keeps its outer-edge openings (floor cells on its outer edge)
# and the shortest distance between each connected pair. An opening is
# (side, index): side in "U", "D", "L", "R"; index counts along that side.
# At level 0 each side has one door, index 0. At level k each side has
# SIZE ** k possible openings, one per edge sub-room at the bottom level.
#
# table[name] = {opening: {other_opening: distance}}, only openings connected
# to at least one other opening (an opening that connects to nothing is a dead
# end and can't be on a shortest path).


def get_level0_table(cells_map):
    """Door-to-door distances inside one room's Cells Map (BFS)."""
    n = len(cells_map)
    board = utils.get_dict_board(cells_map)
    doors = {}
    for i in range(n):
        for j in range(n):
            if board[(i, j)] != ".":
                continue
            if i == 0:
                doors[("U", 0)] = (i, j)
            elif i == n - 1:
                doors[("D", 0)] = (i, j)
            elif j == 0:
                doors[("L", 0)] = (i, j)
            elif j == n - 1:
                doors[("R", 0)] = (i, j)
    door_at = {pos: door for door, pos in doors.items()}

    table = {}
    for door, start in doors.items():
        dist = {start: 0}
        queue = deque([start])
        while queue:
            pos = queue.popleft()
            for nb in utils.get_neighbors(pos, num_dirs=4):
                if board.get(nb) == "." and nb not in dist:
                    dist[nb] = dist[pos] + 1
                    queue.append(nb)
        reached = {
            door_at[pos]: d for pos, d in dist.items()
            if pos in door_at and door_at[pos] != door
        }
        if reached:
            table[door] = reached
    return table


def get_next_level_table(letters_map, tables, per_side):
    """Build a room's level k+1 table from its Letters Map and level-k tables.

    per_side = number of opening indices per side at level k (SIZE ** k).

    Graph nodes are (r, c, opening) for each sub-block's live openings:
    - inside a sub-block: its table distances
    - between neighbors: facing openings with the same index are adjacent
      cells, so 1 step
    Then Dijkstra from each outer-edge opening to every other one.
    """
    n = len(letters_map)
    graph = {}

    def add_edge(a, b, d):
        graph.setdefault(a, {})
        graph[a][b] = min(d, graph[a].get(b, d))

    for r in range(n):
        for c in range(n):
            sub = tables[letters_map[r][c]]
            for a, others in sub.items():
                for b, d in others.items():
                    add_edge((r, c, a), (r, c, b), d)
                side, idx = a
                # Crossing to the neighbor on the right / below (and back).
                if side == "R" and c + 1 < n and ("L", idx) in tables[letters_map[r][c + 1]]:
                    add_edge((r, c, a), (r, c + 1, ("L", idx)), 1)
                    add_edge((r, c + 1, ("L", idx)), (r, c, a), 1)
                if side == "D" and r + 1 < n and ("U", idx) in tables[letters_map[r + 1][c]]:
                    add_edge((r, c, a), (r + 1, c, ("U", idx)), 1)
                    add_edge((r + 1, c, ("U", idx)), (r, c, a), 1)

    # Outer-edge openings of the new block, renumbered along each full side.
    outer = {}
    for node in graph:
        r, c, (side, idx) = node
        if side == "L" and c == 0:
            outer[node] = ("L", r * per_side + idx)
        elif side == "R" and c == n - 1:
            outer[node] = ("R", r * per_side + idx)
        elif side == "U" and r == 0:
            outer[node] = ("U", c * per_side + idx)
        elif side == "D" and r == n - 1:
            outer[node] = ("D", c * per_side + idx)

    table = {}
    for start in outer:
        dist = {start: 0}
        queue = [(0, start)]
        while queue:
            d, node = heapq.heappop(queue)
            if d > dist[node]:
                continue
            for nb, step in graph.get(node, {}).items():
                nd = d + step
                if nd < dist.get(nb, float("inf")):
                    dist[nb] = nd
                    heapq.heappush(queue, (nd, nb))
        reached = {
            outer[node]: d for node, d in dist.items()
            if node in outer and node != start
        }
        if reached:
            table[outer[start]] = reached
    return table


def get_tables(level):
    """Tables for every room at the given level, printing sizes as we go."""
    tables = {name: get_level0_table(cells) for name, (_, cells) in rooms.items()}
    for k in range(level):
        t0 = time.time()
        per_side = SIZE ** k
        tables = {
            name: get_next_level_table(letters, tables, per_side)
            for name, (letters, _) in rooms.items()
        }
        live = sum(len(t) for t in tables.values())
        pairs = sum(len(o) for t in tables.values() for o in t.values())
        print(
            f"  level {k + 1} ({k} expansions): live openings {live:,}, pairs {pairs:,} "
            f"(across {len(rooms)} rooms), T left-to-right {get_left_to_right(tables['T'])}, "
            f"{time.time() - t0:.1f}s"
        )
    return tables


def get_left_to_right(table):
    """Shortest distance from any left-edge opening to any right-edge opening."""
    best = None
    for (side, _), others in table.items():
        if side != "L":
            continue
        for (other_side, _), d in others.items():
            if other_side == "R" and (best is None or d < best):
                best = d
    return best


print("Part 1:")
NUM_EXPANSIONS = 8
tables = get_tables(NUM_EXPANSIONS + 1)
print(get_left_to_right(tables["T"]))



print("Part 2:")
