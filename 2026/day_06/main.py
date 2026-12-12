import math
from fractions import Fraction

import matplotlib.pyplot as plt
import networkx as nx

import utils

filename = "input.txt"
# filename = "input-test.txt"
lines = open(filename, encoding="utf-8").read().splitlines()


# Undirected graph. "5-7,6,2" gives edges 5-7, 5-6, 5-2.
G = nx.Graph()
for line in lines:
    node, others = line.split("-")
    for other in others.split(","):
        G.add_edge(node, other)


def draw_graph(G, with_labels=True):
    nx.draw(G, with_labels=with_labels, node_size=300 if with_labels else 10)
    plt.show()


print("Part 1:")
max_connections = max(degree for _, degree in G.degree())
most_connected = [node for node, degree in G.degree() if degree == max_connections]
# print(max_connections, most_connected)

# Draw it but too dense to see anything. We need to use math~~
# draw_graph(G, with_labels=True)

centrality = nx.betweenness_centrality(G)
max_centrality = max(centrality.values())
most_central = [node for node, value in centrality.items() if value == max_centrality]
print(max_centrality, most_central)



print("Part 2:")
print("max node:", max(int(node) for node in G.nodes), "num nodes:", G.number_of_nodes())


n = math.isqrt(G.number_of_nodes())
assert n * n == G.number_of_nodes()

# Corners have 2 connections, borders 3, everything inside 4.
corners = [node for node, degree in G.degree() if degree == 2]
assert len(corners) == 4


def walk_border(G, start, first, length):
    """Walk a border from corner `start`, stepping first to `first`.

    Each next step is the unplaced neighbor with <= 3 connections (border or corner).
    """
    path = [start, first]
    while len(path) < length:
        candidates = [
            nb for nb in G.neighbors(path[-1])
            if G.degree(nb) <= 3 and nb not in path
        ]
        if len(candidates) != 1:
            return None
        path.append(candidates[0])
    if G.degree(path[-1]) != 2:
        return None
    return path


def is_valid(G, grid):
    n = len(grid)
    if sum(1 for row in grid for node in row if node is not None) != G.number_of_nodes():
        return False
    for i in range(n):
        for j in range(n):
            grid_neighbors = {
                grid[i + di][j + dj]
                for di, dj in [(0, 1), (0, -1), (1, 0), (-1, 0)]
                if 0 <= i + di < n and 0 <= j + dj < n
            }
            if grid_neighbors != set(G.neighbors(grid[i][j])):
                return False
    return True


def fill_grid(G, n, corner, right):
    """Corner at (0, 0), `right` at (0, 1). Returns (ok, grid); grid may be partial."""
    grid = [[None] * n for _ in range(n)]
    down = next(nb for nb in G.neighbors(corner) if nb != right)

    top = walk_border(G, corner, right, n)
    left = walk_border(G, corner, down, n)
    if top is None or left is None:
        return False, grid
    for j, node in enumerate(top):
        grid[0][j] = node
    for i, node in enumerate(left):
        grid[i][0] = node
    placed = set(top) | set(left)

    # Inside: the unplaced node connected to both the cell above and the cell left.
    for i in range(1, n):
        for j in range(1, n):
            candidates = (
                set(G.neighbors(grid[i - 1][j])) & set(G.neighbors(grid[i][j - 1]))
            ) - placed
            if len(candidates) != 1:
                return False, grid
            node = candidates.pop()
            grid[i][j] = node
            placed.add(node)

    return is_valid(G, grid), grid


def fmt(value):
    return str(value.numerator) if value.denominator == 1 else str(value)


def write_html(G, grid, coords=None, filename="index.html"):
    n = len(grid)
    center = (n // 2, n // 2)
    cells = []
    for i, row in enumerate(grid):
        for j, node in enumerate(row):
            if node is None:
                cls = "empty"
            elif (i, j) == center:
                cls = "center"
            else:
                cls = {2: "corner", 3: "border"}.get(G.degree(node), "inside")
            label = node or ""
            if coords and node in coords:
                x, y = coords[node]
                label += f'<span class="coord">{fmt(x)},{fmt(y)}</span>'
            cells.append(f'<div class="cell {cls}">{label}</div>')

    html = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<title>2026 Day 6</title>
<style>
  body {{ font-family: monospace; margin: 16px; }}
  .grid {{ display: grid; grid-template-columns: repeat({n}, 4.2em); gap: 1px; }}
  .cell {{ height: 3em; display: flex; flex-direction: column; align-items: center;
          justify-content: center; font-size: 9px; border: 1px solid #ddd; }}
  .coord {{ font-size: 8px; color: #666; }}
  .center .coord {{ color: #fdd; }}
  .corner {{ background: #f4a261; }}
  .border {{ background: #ffe8a3; }}
  .inside {{ background: #fff; }}
  .center {{ background: #e63946; color: white; font-weight: bold; }}
  .empty  {{ background: #eee; }}
</style>
</head>
<body>
<div class="grid">
{chr(10).join(cells)}
</div>
</body>
</html>
"""
    with open(filename, "w", encoding="utf-8") as f:
        f.write(html)


valid_grids = []
first_attempt = None
for corner in corners:
    for right in G.neighbors(corner):
        ok, grid = fill_grid(G, n, corner, right)
        if first_attempt is None:
            first_attempt = grid
        if ok:
            valid_grids.append(grid)

print("valid orientations:", len(valid_grids))
grid = valid_grids[0] if valid_grids else first_attempt
print("center:", grid[n // 2][n // 2])


# Known coordinates for lights 1, 2, 3 (different for test vs real input).
ANCHORS = {
    "input-test.txt": {"1": (11, 20), "2": (10, 22), "3": (12, 20)},
    "input.txt": {"1": (47, 30), "2": (29, 59), "3": (56, 35)},
}


def get_coords(grid, anchors):
    """Coordinate of cell (i, j) = origin + i * row_step + j * col_step.

    Solve origin, row_step, col_step from the three anchor lights, then fill
    in every cell. Fractions so nothing gets rounded along the way.
    """
    pos = {node: (i, j) for i, row in enumerate(grid) for j, node in enumerate(row)}
    (a, ca), (b, cb), (c, cc) = anchors.items()
    i1, j1 = pos[a]
    di2, dj2 = pos[b][0] - i1, pos[b][1] - j1
    di3, dj3 = pos[c][0] - i1, pos[c][1] - j1
    det = di2 * dj3 - di3 * dj2
    assert det != 0, "anchor lights are in a straight line"

    row_step, col_step, origin = [], [], []
    for k in range(2):  # x, then y
        d2 = Fraction(cb[k] - ca[k])
        d3 = Fraction(cc[k] - ca[k])
        r = (d2 * dj3 - d3 * dj2) / det
        s = (di2 * d3 - di3 * d2) / det
        row_step.append(r)
        col_step.append(s)
        origin.append(ca[k] - i1 * r - j1 * s)

    coords = {}
    for node, (i, j) in pos.items():
        coords[node] = tuple(origin[k] + i * row_step[k] + j * col_step[k] for k in range(2))

    # Sanity check: anchors land where they should.
    for node, expected in anchors.items():
        assert coords[node] == expected, (node, coords[node], expected)
    print("row step:", [fmt(v) for v in row_step], "col step:", [fmt(v) for v in col_step])
    return coords


coords = get_coords(grid, ANCHORS[filename])
write_html(G, grid, coords)
if "2026" in coords:
    x, y = coords["2026"]
    print(f"2026: {fmt(x)},{fmt(y)}")
