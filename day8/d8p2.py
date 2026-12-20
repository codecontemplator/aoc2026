from pathlib import Path
from math import ceil, sqrt

lines = Path(__file__).with_name("input.txt").read_text().splitlines()

seed, start, length = [line.split(": ")[1] for line in lines]
start = int(start) + 100_000_000_000_000
length = int(length)
s = len(seed)


def step(p):
    return ceil((sqrt(1 + 8 * (p - s)) - 1) / 2)


def L(n):
    return s + n * (n + 1) // 2


def char_at(p):
    if p <= s:
        return seed[p - 1]

    n = step(p)
    return char_at(L(n) - p + n)


print("".join(char_at(p) for p in range(start, start + length)))