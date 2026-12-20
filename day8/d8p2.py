from pathlib import Path
import re
from math import ceil, sqrt

input_path = Path(__file__).with_name("input.txt")
lines = input_path.read_text().splitlines()

seed = re.match(r"^Seed: (.+)$", lines[0]).group(1)
seedlen = len(seed)
password_start = int(re.match(r"^Password start: (\d+)$", lines[1]).group(1)) + 100000000000000
password_len = int(re.match(r"^Password length: (\d+)$", lines[2]).group(1))

def step(position):
    return ceil((sqrt(1 + 8 * (position - seedlen)) - 1) / 2)

def total_string_length(step):
    return seedlen + step * (step + 1) // 2

def ancestor(position):
    if position <= seedlen:
        return position
    n = step(position)
    Ln = total_string_length(n)
    p = position
    pa = Ln - p + n
    assert n <= pa <= 2 * n - 1
    assert pa < position
    return pa

def root(position):
    while position > seedlen:
        position = ancestor(position)
    return position

def root_char(position):
    return seed[root(position)-1]

password = "".join([
    root_char(i)
    for i in range(password_start, password_start + password_len)
])

print(password)