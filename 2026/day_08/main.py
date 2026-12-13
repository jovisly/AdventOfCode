import utils

filename = "input.txt"
# filename = "input-test.txt"
lines = open(filename, encoding="utf-8").read().splitlines()

# Input: seed, password start (1-based), password length; one per line,
# each as "label: value" (or just the value).
values = [line.split(":")[-1].strip() for line in lines if line.strip()]
seed = values[0]
start = int(values[1])
length = int(values[2])


def get_password(seed, start, length):
    s = seed
    step = 1
    # Keep extending until the string contains the whole password.
    while len(s) < start - 1 + length:
        # Step N: take the N letters starting at the Nth letter (1-based),
        # and append them in reverse.
        chunk = s[step - 1 : step - 1 + step]
        s += chunk[::-1]
        step += 1
    return s[start - 1 : start - 1 + length]


print("Part 1:", get_password(seed, start, length))


def get_password_big(seed, start, length, verbose=True):
    """Same extension, but only keep the start of the string.

    Step n reads positions n .. 2n-1 (1-based), so if the last step is
    n_final, only the first 2 * n_final letters ever get read. Beyond that we
    only track the total length as a number, and grab the password letters
    out of whichever appended chunks cover them.
    """
    first = start - 1           # 0-based index of first password letter
    end = start - 1 + length    # 0-based index just past the password

    # How many steps until the string covers the whole password.
    n_final = 0
    total_len = len(seed)
    while total_len < end:
        n_final += 1
        total_len += n_final
    cap = 2 * n_final

    prefix = bytearray(seed, "ascii")
    found = {}

    # Password letters that are already in the seed.
    for i in range(max(first, 0), min(end, len(seed))):
        found[i] = prefix[i]

    total_len = len(seed)
    for step in range(1, n_final + 1):
        if verbose and step % 1_000_000 == 0:
            print(f"step {step:_} out of {n_final:_}")

        # Step N: take N letters starting at the Nth letter, reversed.
        # We don't build the whole chunk (that'd be 100 trillion copies in
        # total); the k-th letter of the reversed chunk is
        # prefix[2 * step - 2 - k], so we only read the letters we need.
        last = 2 * step - 2

        # This chunk lands at positions total_len .. total_len + step - 1.
        lo = max(first, total_len)
        hi = min(end, total_len + step)
        for i in range(lo, hi):
            found[i] = prefix[last - (i - total_len)]

        # Only keep growing the prefix up to what later steps will read.
        if len(prefix) < cap:
            m = min(step, cap - len(prefix))
            prefix += prefix[last + 1 - m : last + 1][::-1]
        total_len += step

    return "".join(chr(found[i]) for i in range(first, end))


# Sanity check: the new version matches the plain one on small offsets.
for offset in range(0, 3_000, 101):
    assert get_password_big(seed, start + offset, length, verbose=False) == \
        get_password(seed, start + offset, length), offset

# Example answer for the test input is edebcaac.
OFFSET = 100_000_000_000_000
print("Part 2:", get_password_big(seed, start + OFFSET, length))
