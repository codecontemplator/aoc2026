from collections import deque, defaultdict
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

def solve_center(graph):
    N = isqrt(len(graph))
    corners = [node for node, neighbours in graph.items() if len(neighbours) == 2]
    distance1 = bfs(graph, corners[0])
    non_diag_corners = [ corner for corner in corners if distance1[corner] == N-1 ]
    distance2 = bfs(graph, non_diag_corners[0])
    centers = [ node for node in graph if distance1[node] == N-1 and distance2[node] == N-1 ]
    return centers[0]

input_path = Path(__file__).with_name("input.txt")
graph = parse_graph(input_path.read_text().splitlines())

print(solve_center(graph))
