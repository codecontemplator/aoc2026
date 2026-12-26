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
        square
        for square in candidates
        if all(grid[y][x] == '#' for x, y in square)
    )    
    return sum(1 for _ in squares)

input_path = Path(__file__).with_name("input.txt")
grid = input_path.read_text().splitlines()
print(solve(grid))