import sys
from pathlib import Path
import re

sys.setrecursionlimit(10_000)

def parse(button):
    if m := re.fullmatch(r"\[(\d+)\]", button):
        digits = m[1]
        return lambda x: int(str(x) + digits)

    if m := re.fullmatch(r"\[\*(\d+)\]", button):
        factor = int(m[1])
        return lambda x: x * factor

    if m := re.fullmatch(r"\[/(\d+)\]", button):
        divisor = int(m[1])
        return lambda x: x // divisor

    if m := re.fullmatch(r"\[(\d+)->(\d+)\]", button):
        a, b = m.groups()
        return lambda x: int(str(x).replace(a, b))

    if button == "[oct]":
        return lambda x: int(format(x, "o"))

    if button == "[bksp]":
        return lambda x: x // 10

    raise ValueError(f"Invalid button: {button}")


def solve(puzzle_input):
    operations = [parse(token) for token in puzzle_input.split()]

    def search(current, values):
        values.update({current})

        for op in operations:
            next = op(current)
            if next not in values and next < 10_000:
                search(next, values)

        return values

    return sum(search(0, set()))

#input = "[9] [*9] [/2] [1->9] [oct] [bksp]"
input = "[1->9] [7] [9] [*5] [bksp] [*9] [oct] [/3] [0->4]"

print(solve(input))