import random

import utils

filename = "input.txt"
filename = "input-test.txt"
lines = open(filename, encoding="utf-8").read().splitlines()


# Each rule takes a line and returns its answer, or None if the rule doesn't apply.
def rule_all_question(line):
    """All ? -> 1."""
    if set(line) == {"?"}:
        return 1
    return None


def rule_one_letter(line):
    """All ? except one letter -> 1."""
    if sum(1 for c in line if c != "?") == 1:
        return 1
    return None


def rule_one_unique_letter(line):
    """Only 1 unique letter (any number of times) -> 1."""
    if len(set(line) - {"?"}) == 1:
        return 1
    return None


def rule_two_consecutive_letters(line):
    """All ? except two different letters right next to each other, e.g. ?rv, ???rv??? -> 2."""
    letter_positions = [i for i, c in enumerate(line) if c != "?"]
    if (
        len(letter_positions) == 2
        and letter_positions[1] - letter_positions[0] == 1
        and line[letter_positions[0]] != line[letter_positions[1]]
    ):
        return 2
    return None


def rule_three_consecutive_different_letters(line):
    """All ? except three different letters right next to each other -> 3."""
    letter_positions = [i for i, c in enumerate(line) if c != "?"]
    if (
        len(letter_positions) == 3
        and letter_positions[2] - letter_positions[0] == 2
        and len({line[i] for i in letter_positions}) == 3
    ):
        return 3
    return None


RULES = [
    rule_all_question,
    rule_one_letter,
    rule_one_unique_letter,
    rule_two_consecutive_letters,
    rule_three_consecutive_different_letters,
]


print("Part 1:")
print("total lines:", len(lines))

answers = {}
covered_by = {rule.__name__: 0 for rule in RULES}
for idx, line in enumerate(lines):
    for rule in RULES:
        answer = rule(line)
        if answer is not None:
            answers[idx] = answer
            covered_by[rule.__name__] += 1
            break

for name, count in covered_by.items():
    print(f"  {name}: {count}")

uncovered = [line for idx, line in enumerate(lines) if idx not in answers]
print("covered:", len(answers), "uncovered:", len(uncovered))
for line in random.sample(uncovered, min(20, len(uncovered))):
    print("  ", line)

print("sum of covered answers:", sum(answers.values()))


print("Part 2:")
