import utils

filename = "input.txt"
filename = "input-test.txt"
lines = open(filename, encoding="utf-8").read().splitlines()

dict_board = utils.get_dict_board(lines)
n = len(lines)

num_squares = 0
# Square of size s has corners s - 1 apart.
for size in range(2, n + 1):
    offset = size - 1
    print(f"size {size} out of {n}")
    i = 0
    while True:
        j = 0
        # Done with this size once the bottom corners fall off the board.
        if (i + offset, 0) not in dict_board:
            break
        while True:
            corners = [
                (i, j),
                (i, j + offset),
                (i + offset, j),
                (i + offset, j + offset),
            ]
            # Done with this row once any corner falls off the board.
            if not all(c in dict_board for c in corners):
                break
            if all(dict_board[c] == "#" for c in corners):
                num_squares += 1
            j += 1
        i += 1

print("Part 1:", num_squares)



print("Part 2:")
