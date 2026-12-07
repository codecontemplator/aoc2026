from pathlib import Path
import re

rules = [
    re.compile(r"(?P<symbol>[A-Z]+) is at (?P<x>\d+),(?P<y>\d+)"),
    re.compile(r"(?P<symbol>[A-Z]+) is (?P<dx>[+-]?\d+),(?P<dy>[+-]?\d+) from (?P<ref>[A-Z]+)"),
    re.compile(r"(?P<symbol>[A-Z]+) is between (?P<ref1>[A-Z]+) and (?P<ref2>[A-Z]+)")
]

input_path = Path(__file__).with_name("input.txt")
lines = input_path.read_text().splitlines()

def parse_line(line):
    for rule in rules:
        if match := rule.fullmatch(line.strip()):
            fields = match.groupdict()

            for key in ("x", "y", "dx", "dy"):
                if key in fields:
                    fields[key] = int(fields[key])

            return { **fields }

    raise ValueError(f"No matching rule: {line}")

definitions = {
    definition["symbol"]: definition
    for definition in map(parse_line, lines)
}

def evaluate(symbol):
    match definitions[symbol]:
        case {"x": x, "y": y}:
            return x, y

        case {"dx": dx, "dy": dy, "ref": ref}:
            x, y = evaluate(ref)
            return x + dx, y + dy

        case {"ref1": ref1, "ref2": ref2}:
            x1, y1 = evaluate(ref1)
            x2, y2 = evaluate(ref2)
            return (x1 + x2) // 2, (y1 + y2) // 2

result = evaluate("SHOVEL")
print(f"{result[0]},{result[1]}")
