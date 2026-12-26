from collections import Counter
from pathlib import Path

waypoints = "roygbv"

def calc_delta(wp, curpos):
    wapos = waypoints.index(wp)
    if wapos >= curpos:
        delta = wapos - curpos
    else:
        delta = len(waypoints) - curpos + wapos
    if delta == 0:
        delta = len(waypoints)
    return delta

input_path = Path(__file__).with_name("input.txt")
program = input_path.read_text().strip()

available = Counter(program)
print(f"available: {available}")

totalsteps = 0
curpos = 0
for i in range(len(program)):
    candidates = [c for c in available if available[c] > 0]
    print(f"step {i}: candidates: {candidates}")
    deltas = [ (c, calc_delta(c, curpos)) for c in candidates ]
    candidate, max_delta = max(deltas, key=lambda x: x[1])
    wapos = waypoints.index(candidate)
    totalsteps += max_delta
    curpos = wapos
    available[candidate] -= 1

print(f"totalsteps: {totalsteps}")
