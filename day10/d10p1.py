from collections import deque
from math import prod
from pathlib import Path


def parse(region):
    graph = {}
    robots = set()
    shelters = set()

    for y, row in enumerate(region.splitlines()):
        for x, tile in enumerate(row):
            if tile == "#":
                continue

            pos = (x, y)
            graph[pos] = set()

            if tile == "@":
                robots.add(pos)
            elif tile == "S":
                shelters.add(pos)

            for neighbour in ((x - 1, y), (x, y - 1)):
                if neighbour in graph:
                    graph[pos].add(neighbour)
                    graph[neighbour].add(pos)

    return graph, robots, shelters

def bfs(graph, start):
    distances = {start: 0}
    queue = deque([start])

    while queue:
        node = queue.popleft()

        for neighbour in graph[node]:
            if neighbour not in distances:
                distances[neighbour] = distances[node] + 1
                queue.append(neighbour)

    return distances

def solve_region(graph, robots, shelters):
    total = 0

    for robot in robots:
        distances = bfs(graph, robot)
        shelter, = shelters & distances.keys()
        total += distances[shelter]

    return total



regions = Path(__file__).with_name("input.txt").read_text().strip().split("\n\n")
result = prod(solve_region(*parse(region)) for region in regions)
print(result)