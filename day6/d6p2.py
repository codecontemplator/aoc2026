from collections import deque, defaultdict
from itertools import product
from pathlib import Path
from math import isqrt

def parse_graph(lines):
    graph = defaultdict(list)

    for line in lines:
        left, right = line.split("-")
        node = int(left)

        for neighbour in map(int, right.split(",")):
            graph[node].append(neighbour)
            graph[neighbour].append(node)

    return dict(graph)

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


def find_transform(p1, p2, p3):
    for swap, sx, sy in product([False, True], [1, -1], [1, -1]):

        def transform(p):
            x = p[0] - p1[0]
            y = p[1] - p1[1]

            if swap:
                x, y = y, x

            return 47 + sx * x, 30 + sy * y

        if transform(p2) == (29, 59) and transform(p3) == (56, 35):
            return transform

    raise ValueError("No valid transformation found")

def solve_2026(graph):
    N = isqrt(len(graph))
    corners = [node for node, neighbours in graph.items() if len(neighbours) == 2]
    distance1 = bfs(graph, corners[0])
    non_diag_corners = [ corner for corner in corners if distance1[corner] == N-1 ]
    distance2 = bfs(graph, non_diag_corners[0])
    def coordinates(node):
        d1 = distance1[node]
        d2 = distance2[node]
        x = (d1 - d2 + N - 1) // 2
        y = (d1 + d2 - N + 1) // 2
        return x, y

    p1 = coordinates(1)
    p2 = coordinates(2)
    p3 = coordinates(3)
    target = coordinates(2026)

    transform = find_transform(p1, p2, p3)
    return transform(target)

input_path = Path(__file__).with_name("input.txt")
graph = parse_graph(input_path.read_text().splitlines())

assert bfs(graph, 1)[2] == 47
assert bfs(graph, 1)[3] == 14
assert bfs(graph, 2)[3] == 51

x, y = solve_2026(graph)
print(f"{x},{y}")

