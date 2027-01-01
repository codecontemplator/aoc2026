from collections import deque
from math import prod
from pathlib import Path
from heapq import heappop, heappush
from itertools import count

def parse(region):
    paths = set()
    robots = set()
    shelters = set()

    for y, row in enumerate(region.splitlines()):
        for x, tile in enumerate(row):
            if tile == "#":
                continue

            pos = (x, y)
            paths.add(pos)

            if tile == "@":
                robots.add(pos)
            elif tile == "S":
                shelters.add(pos)

    return paths, robots, shelters

directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]

def neighbours(graph, state):
    for dx, dy in directions:
        yield tuple(
            (x + dx, y + dy) if (x + dx, y + dy) in graph
            else (x, y)
            for x, y in state
        )

def bfs(paths, start):
    distances = {start: 0}
    queue = deque([start])

    while queue:
        x, y = queue.popleft()

        for dx, dy in directions:
            neighbour = (x + dx, y + dy)

            if neighbour in paths and neighbour not in distances:
                distances[neighbour] = distances[(x, y)] + 1
                queue.append(neighbour)

    return distances

def astar(start, neighbours, is_goal, heuristic):
    distances = {start: 0}
    counter = count()
    queue = [(heuristic(start), 0, next(counter), start)]

    while queue:
        _, neg_cost, _, node = heappop(queue)
        cost = -neg_cost

        if cost > distances[node]:
            continue

        if is_goal(node):
            return cost

        for neighbour in neighbours(node):
            new_cost = cost + 1

            if neighbour not in distances or new_cost < distances[neighbour]:
                distances[neighbour] = new_cost
                priority = new_cost + heuristic(neighbour)

                heappush(queue, (
                    priority, -new_cost, next(counter), neighbour
                ))

    raise ValueError("No solution found")

def solve_region(graph, robots, shelters):
    distances = {}

    for shelter in shelters:
        distances.update(bfs(graph, shelter))

    def heuristic(state):
        return max(distances[pos] for pos in state)

    return astar(
        tuple(robots),
        lambda state: neighbours(graph, state),
        lambda state: all(pos in shelters for pos in state),
        heuristic
    )

regions = Path(__file__).with_name("input.txt").read_text().strip().split("\n\n")
# result = prod(solve_region(*parse(region)) for region in regions)
# print(result)

results = []

for i, region in enumerate(regions, 1):
    print(f"Solving region {i}...")
    result = solve_region(*parse(region))
    print(result)
    results.append(result)

print(prod(results))