from pathlib import Path


def solve(grid):
    ydim = len(grid)
    xdim = len(grid[0])
    smax = max(xdim, ydim)
    candidates = (
        (x, y, s)
        for x in range(xdim)
        for y in range(ydim)
        for s in range(1, smax)
        if x + s < xdim and y + s < ydim
    )
    squares = (
        (x,y,s)
        for (x,y,s) in candidates
        if grid[y][x] == '#' and grid[y][x+s] == '#' and grid[y+s][x] == '#' and grid[y+s][x+s] == '#'
    )
    return sum(1 for _ in squares)

input_path = Path(__file__).with_name("input.txt")
grid = input_path.read_text().splitlines()
print(solve(grid))
