from pathlib import Path


def solve(grid):
    ydim = len(grid)
    xdim = len(grid[0])
    smax = max(xdim, ydim)
    candidates = (
        ((x+ss, y), (x+s, y+ss), (x+s-ss, y+s), (x, y+s-ss))
        for x in range(xdim)
        for y in range(ydim)
        for s in range(1, smax)
        if x + s < xdim and y + s < ydim
        for ss in range(s)
    )
    squares = (
        ((x1,y1), (x2,y2), (x3,y3), (x4,y4))
        for ((x1,y1), (x2,y2), (x3,y3), (x4,y4)) in candidates
        if grid[y1][x1] == '#' and grid[y2][x2] == '#' and grid[y3][x3] == '#' and grid[y4][x4] == '#'
    )
    return sum(1 for _ in squares)

input_path = Path(__file__).with_name("input.txt")
grid = input_path.read_text().splitlines()
print(solve(grid))