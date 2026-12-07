from pathlib import Path
import re

rule1 = re.compile(r"(?P<DEF>[A-Z]+) is at (?P<X>\d+),(?P<Y>\d+)")
rule2 = re.compile(r"(?P<DEF>[A-Z]+) is (?P<DX>[+-]?\d+),(?P<DY>[+-]?\d+) from (?P<REF>[A-Z]+)")
rule3 = re.compile(r"(?P<DEF>[A-Z]+) is between (?P<REF1>[A-Z]+) and (?P<REF2>[A-Z]+)")

input_path = Path(__file__).with_name("input.txt")
lines = input_path.read_text().splitlines()

def parse_line(line):
    line = line.strip()

    match = rule1.fullmatch(line)
    if match:
        return { "symbol": match["DEF"],  "ruleid":1, "x": int(match["X"]), "y": int(match["Y"]) }

    match = rule2.fullmatch(line)
    if match:
        return { "symbol": match["DEF"],  "ruleid":2, "dx": int(match["DX"]), "dy": int(match["DY"]), "ref": match["REF"] }

    match = rule3.fullmatch(line)
    if match:
        return { "symbol": match["DEF"],  "ruleid":3, "ref1": match["REF1"], "ref2": match["REF2"] }

    raise ValueError(f"No matching rule: {line}")


definitions = {
    definition["symbol"]: definition
    for definition in map(parse_line, lines)
}

def evaluate(symbol):
    rule = definitions[symbol]
    match rule["ruleid"]:
        case 1:
            return (rule["x"], rule["y"])
        case 2:
            (x, y) = evaluate(rule["ref"])
            return (x + rule["dx"], y + rule["dy"])
        case 3:
            (x1, y1) = evaluate(rule["ref1"])
            (x2, y2) = evaluate(rule["ref2"])
            return ((x1+x2)//2, (y1+y2)//2)

result = evaluate("SHOVEL")
print(f"{result[0]},{result[1]}")
