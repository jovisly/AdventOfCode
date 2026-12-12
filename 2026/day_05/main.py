import re
from collections import deque

import utils

filename = "input.txt"
# filename = "input-test.txt"
text = open(filename, encoding="utf-8").read()

# Grab everything between brackets, so it works whether the buttons are all on
# one line or one per line.
buttons = re.findall(r"\[([^\]]+)\]", text)


def press(display, button):
    if button == "oct":
        return int(oct(display)[2:])
    elif button == "bksp":
        # Single digit -> 0, and 0 stays 0.
        return display // 10
    elif button.startswith("*"):
        return display * int(button[1:])
    elif button.startswith("/"):
        return display // int(button[1:])
    elif "->" in button:
        a, b = button.split("->")
        return int(str(display).replace(a, b))
    elif button.isdigit():
        if display == 0:
            return int(button)
        return int(str(display) + button)
    else:
        raise ValueError(f"Unknown button: {button}")


def get_reachable(buttons, max_presses):
    reachable = {0}
    current = {0}
    for _ in range(max_presses):
        next_states = set()
        for display in current:
            for button in buttons:
                next_states.add(press(display, button))
        reachable |= next_states
        current = next_states
    return reachable


print("Part 1:")
reachable = get_reachable(buttons, 3)
print(sorted(reachable))
print(sum(reachable))


print("Part 2:")
MAX_DISPLAY = 9999


def press_capped(display, button):
    """Same as press, but a button that would go past four digits does nothing."""
    new_display = press(display, button)
    if new_display > MAX_DISPLAY:
        return display
    return new_display


def get_all_reachable(buttons):
    seen = {0}
    queue = deque([0])
    while queue:
        display = queue.popleft()
        for button in buttons:
            new_display = press_capped(display, button)
            # Already seen this number -> that path has terminated.
            if new_display in seen:
                continue
            seen.add(new_display)
            queue.append(new_display)
    # Queue is empty: no button on any number gives a new number.
    return seen


all_reachable = get_all_reachable(buttons)
print(sum(all_reachable))
