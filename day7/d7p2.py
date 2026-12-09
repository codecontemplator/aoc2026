from pathlib import Path
import re
import numpy as np
from scipy.linalg import null_space

rules_patterns = [
    re.compile(r"(?P<symbol>[A-Z]+) is at (?P<x>\d+),(?P<y>\d+)"),
    re.compile(r"(?P<symbol>[A-Z]+) is (?P<dx>[+-]?\d+),(?P<dy>[+-]?\d+) from (?P<ref>[A-Z]+)"),
    re.compile(r"(?P<symbol>[A-Z]+) is between (?P<ref1>[A-Z]+) and (?P<ref2>[A-Z]+)")
]

input_path = Path(__file__).with_name("input.txt")
lines = input_path.read_text().splitlines()

symbols = sorted(set(re.findall(r"[A-Z]+", "\n".join(lines))))
symbol_index = {
    symbol: i
    for i, symbol in enumerate(symbols)
}

def parse_line(line):
    for rule_pattern in rules_patterns:
        if match := rule_pattern.fullmatch(line.strip()):
            fields = match.groupdict()

            for key in ("x", "y", "dx", "dy"):
                if key in fields:
                    fields[key] = int(fields[key])

            return fields

    raise ValueError(f"No matching rule: {line}")

rules = [parse_line(line) for line in lines]

M = np.zeros((len(rules), len(symbols)))
B = np.zeros((len(rules), 2))

for row_index, rule in enumerate(rules):
    match rule:
        case { "symbol": symbol, "x": x, "y": y}:
            M[row_index, symbol_index[symbol]] = 1
            B[row_index] = (x, y)
        case { "symbol": symbol, "dx": dx, "dy": dy, "ref": ref}:
            M[row_index, symbol_index[symbol]] += 1
            M[row_index, symbol_index[ref]] -= 1
            B[row_index] = (dx, dy)

        case { "symbol": symbol, "ref1": ref1, "ref2": ref2}:
            M[row_index, symbol_index[symbol]] += 2
            M[row_index, symbol_index[ref1]] -= 1
            M[row_index, symbol_index[ref2]] -= 1
            B[row_index] = (0, 0)


# Solve equation system
P, _, rank, _ = np.linalg.lstsq(M, B, rcond=None)

N = null_space(M)
x_index = symbol_index["X"]
is_unique = np.allclose(N[x_index], 0)  # undetermined equation system. should check for uniqueness of X
is_valid = np.allclose(M @ P, B)  # sanity check

print("Rank:", rank)
print("Null space dimension:", N.shape[1])
print("Valid solution:", is_valid)
print("Unique X:", is_unique)
print("Coordinates:", P[x_index])

print(*np.rint(P[x_index]).astype(int), sep=",")