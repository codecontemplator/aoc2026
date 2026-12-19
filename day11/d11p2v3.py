from pathlib import Path
import re
from math import inf
from collections import defaultdict

pattern = re.compile(
    r"acc = "
    r"(?:acc \+ (?P<add>-?\d+)|(?P<sub>-?\d+) - acc)"
    r"(?: if acc (?P<op>[<>]) (?P<threshold>-?\d+))?"
)

def parse(line):
    m = pattern.fullmatch(line)

    if not m:
        raise ValueError(f"Invalid instruction: {line}")

    if m["add"] is not None:
        a, b = 1, int(m["add"])
    else:
        a, b = -1, int(m["sub"])

    condition = (
        (m["op"], int(m["threshold"]))
        if m["op"] else None
    )

    return a, b, condition

def partition(intervals, condition):
    if condition is None:
        return [], intervals

    op, threshold = condition
    cut = threshold if op == '<' else threshold + 1

    left, right = [], []

    for start, stop, count in intervals:
        if stop <= cut:
            left.append((start, stop, count))
        elif start >= cut:
            right.append((start, stop, count))
        else:
            left.append((start, cut, count))
            right.append((cut, stop, count))

    return (right, left) if op == '<' else (left, right)
                
    
def transform_interval(interval, a, b):
    start, stop, count = interval
    if a == 1: # translation
        return start + b, stop + b, count
    if a == -1: # reflection
        return b - stop + 1, b - start + 1, count
    raise ValueError(f"Unsupported coefficient: {a}")    
        
def normalize(intervals):
    events = defaultdict(int)

    for start, stop, count in intervals:
        events[start] += count
        events[stop] -= count

    normalized = []
    count = 0
    current_pos = None

    for position, delta in sorted(events.items()):
        if delta == 0:
            continue

        if count > 0:
            normalized.append((current_pos, position, count))

        current_pos = position
        count += delta

    assert count == 0
    return normalized

def transform(intervals, a, b, condition):
    unaffected, affected = partition(intervals, condition)
    transformed = [ transform_interval(interval, a, b) for interval in affected ]
    return normalize(unaffected + transformed)

def multiplicity(intervals, value):
    for start, stop, count in intervals:
        if start <= value < stop:
            return count
    return 0

input_path = Path(__file__).with_name("input.txt")
lines = input_path.read_text().splitlines()


intervals = [(-inf, inf, 1)]

for line in lines:
    a, b, condition = parse(line)
    intervals = transform(intervals, a, b, condition)

print(multiplicity(intervals, 2026))

