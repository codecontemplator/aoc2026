

from pathlib import Path


input_path = Path(__file__).with_name("input.txt")
program = input_path.read_text().strip()
#program = "obbvb"

waypoints = "roygbv"

totalsteps = 0
curpos = 0
for i in range(len(program)):
    wp = program[i]
    wapos = waypoints.index(wp)
    if wapos >= curpos:
        delta = wapos - curpos
    else:
        delta = len(waypoints) - curpos + wapos
    if delta == 0:
        delta = len(waypoints)
    totalsteps += delta
    curpos = wapos
    print(f"step {i}: {wp} at {wapos}, curpos {curpos}, delta {delta}")

print(f"totalsteps: {totalsteps}")