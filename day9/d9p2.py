from dataclasses import dataclass
from enum import Enum, auto
from pathlib import Path
from collections import defaultdict, Counter

class State(Enum):
    UNKNOWN = auto()
    REQUIRED = auto()
    FORBIDDEN = auto()

class Direction(Enum):
    NORTH = (0, -1)
    EAST  = (1, 0)
    SOUTH = (0, 1)
    WEST  = (-1, 0)

@dataclass
class Edge:
    state: State = State.UNKNOWN

    def set_state(self, state: State) -> bool:
        if self.state == state:
            return False

        if self.state != State.UNKNOWN:
            raise ValueError("Conflicting edge states")

        self.state = state
        return True
        
@dataclass
class Cell:
    edges: dict[Direction, Edge]

    def deduce(self) -> bool:
        counts = Counter(edge.state for edge in self.edges.values())

        if not counts[State.UNKNOWN]:
            return False

        if counts[State.FORBIDDEN] == 2:
            new_state = State.REQUIRED
        elif counts[State.REQUIRED] == 2:
            new_state = State.FORBIDDEN
        else:
            return False
                
        for edge in self.edges.values():
            if edge.state == State.UNKNOWN:
                edge.set_state(new_state)

        return True

N, E, S, W = Direction

connections = {
    '#': set(),
    '|': {N, S},
    '-': {E, W},
    'F': {S, E},
    '7': {S, W},
    'L': {N, E},
    'J': {N, W},
}

def init_graph(lines: list[str]) -> dict[tuple[int, int], Cell]:
    width = len(lines[0])
    height = len(lines)    
    print(width, height)
    edges = defaultdict(Edge)

    def edge_key(x, y, direction):
        match direction:
            case Direction.NORTH:
                return (x, y - 1, Direction.SOUTH)
            case Direction.WEST:
                return (x - 1, y, Direction.EAST)
            case _:
                return (x, y, direction)

    cells = {
        (x, y): Cell({
            d: edges[edge_key(x, y, d)]
            for d in Direction
        })
        for y in range(height)
        for x in range(width)
    }

    for (x,y), cell in cells.items():
        for direction, edge in cell.edges.items():
            dx, dy = direction.value
            if (x + dx, y + dy) not in cells:
                edge.set_state(State.FORBIDDEN)

        symbol = lines[y][x]
        if symbol == '.':
            continue

        for direction, edge in cell.edges.items():
            state = (
                State.REQUIRED
                if direction in connections[symbol]
                else State.FORBIDDEN
            )
            edge.set_state(state)
    
    return cells

def deduce(cells):
    def deduce_step(cells) -> bool:
        updated = False
        for cell in cells.values():
            updated |= cell.deduce()
        return updated

    while deduce_step(cells):
        pass

costs = {'#': 0, '|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}
shape_cost = {
    frozenset(directions): costs[symbol]
    for symbol, directions in connections.items()
}

def cost(x, y, cell):
    required_directions = frozenset(
        direction
        for direction, edge in cell.edges.items()
        if edge.state == State.REQUIRED
    )

    return shape_cost.get(required_directions, 0) * (1 + y + 1000 * x)

input_path = Path(__file__).with_name("input.txt")
lines = input_path.read_text().splitlines()    
cells = init_graph(lines)

deduce(cells)

total_cost = sum(
    cost(x, y, cell)
    for (x, y), cell in cells.items()
)

print(total_cost)

undetermined = sum(
    any(edge.state == State.UNKNOWN for edge in cell.edges.values())
    for cell in cells.values()
)

print(f"Undetermined cells: {undetermined} / {len(cells)}")

distribution = Counter(
    sum(edge.state == State.UNKNOWN for edge in cell.edges.values())
    for cell in cells.values()
)

print(distribution)

import matplotlib
matplotlib.use('Agg')

import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

def find_components(cells, state):
    visited = set()
    components = []

    for pos, cell in cells.items():
        if pos in visited:
            continue

        if not any(edge.state == state for edge in cell.edges.values()):
            continue

        component = set()
        stack = [pos]

        while stack:
            pos = stack.pop()

            if pos in visited:
                continue

            visited.add(pos)
            component.add(pos)

            x, y = pos
            for direction, edge in cells[pos].edges.items():
                if edge.state == state:
                    dx, dy = direction.value
                    stack.append((x + dx, y + dy))

        components.append(component)

    return components

def visualize(cells, lines):
    height = len(lines)
    width = len(lines[0])

    required = []
    unknown = []
    undetermined = []
    blockers = []

    for (x, y), cell in cells.items():
        if lines[y][x] == '#':
            blockers.append((x, y))
            continue

        if any(edge.state == State.UNKNOWN
               for edge in cell.edges.values()):
            undetermined.append((x, y))

        # Each edge should only be drawn once
        for direction in (E, S):
            edge = cell.edges[direction]
            dx, dy = direction.value
            segment = [(x, y), (x + dx, y + dy)]

            match edge.state:
                case State.REQUIRED:
                    required.append(segment)
                case State.UNKNOWN:
                    unknown.append(segment)

    fig, ax = plt.subplots(figsize=(16, 16))

    ax.add_collection(LineCollection(
        unknown,
        colors='lightgray',
        linewidths=1,
        zorder=1
    ))

    ax.add_collection(LineCollection(
        required,
        colors='royalblue',
        linewidths=1.5,
        zorder=2
    ))

    if undetermined:
        ax.scatter(
            *zip(*undetermined),
            color='crimson',
            s=8,
            zorder=3
        )

    if blockers:
        ax.scatter(
            *zip(*blockers),
            color='black',
            marker='s',
            s=12,
            zorder=4
        )

    ax.set_xlim(-1, width)
    ax.set_ylim(height, -1)
    ax.set_aspect('equal')
    ax.axis('off')

    plt.tight_layout()
    plt.savefig('graph.png', dpi=300, bbox_inches='tight')
    plt.close(fig)

import matplotlib
matplotlib.use('Agg')

import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from colorsys import hsv_to_rgb


def visualize_components(cells, lines, state, filename):
    height = len(lines)
    width = len(lines[0])

    components = find_components(cells, state)

    segments = []
    colors = []
    endpoints = []
    blockers = []

    for i, component in enumerate(components):
        # Golden ratio for distributing hues
        hue = (i * 0.618033988749895) % 1
        color = hsv_to_rgb(hue, 0.75, 1.0)

        for x, y in component:
            cell = cells[x, y]

            degree = sum(
                edge.state == state
                for edge in cell.edges.values()
            )

            if degree == 1:
                endpoints.append((x, y))

            for direction in (E, S):
                edge = cell.edges[direction]

                if edge.state == state:
                    dx, dy = direction.value
                    segments.append([
                        (x, y),
                        (x + dx, y + dy)
                    ])
                    colors.append(color)

    blockers = [
        (x, y)
        for x, y in cells
        if lines[y][x] == '#'
    ]

    background = '#10141c'

    fig, ax = plt.subplots(figsize=(20, 20))
    fig.patch.set_facecolor(background)
    ax.set_facecolor(background)

    ax.add_collection(LineCollection(
        segments,
        colors=colors,
        linewidths=1.8,
        capstyle='round'
    ))

    if endpoints:
        ax.scatter(
            *zip(*endpoints),
            color='white',
            s=8,
            zorder=3
        )

    if blockers:
        ax.scatter(
            *zip(*blockers),
            color='#555555',
            marker='s',
            s=12,
            zorder=4
        )

    ax.set_xlim(-1, width)
    ax.set_ylim(height, -1)
    ax.set_aspect('equal')
    ax.axis('off')

    plt.tight_layout()
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    plt.close(fig)

# visualize(cells, lines)

# visualize_components(
#     cells, lines, State.REQUIRED, 'required.png'
# )

# visualize_components(
#     cells, lines, State.UNKNOWN, 'unknown.png'
# )

# for state in (State.REQUIRED, State.UNKNOWN):
#     components = find_components(cells, state)
#     sizes = [len(c) for c in components]

#     print(state.name)
#     print(f"  Components: {len(sizes)}")
#     if sizes:
#         print(f"  Largest:    {max(sizes)}")
#         print(f"  Average:    {sum(sizes)/len(sizes):.2f}")
#         print(f"  Top 10:     {sorted(sizes, reverse=True)[:10]}")

from math import comb

endpoints = {
    pos
    for pos, cell in cells.items()
    if sum(
        edge.state == State.REQUIRED
        for edge in cell.edges.values()
    ) == 1
}

components = find_components(cells, State.UNKNOWN)

counts = [
    len(component & endpoints)
    for component in components
]

print(Counter(counts))
print("Candidate pairs:", sum(comb(n, 2) for n in counts))


def find_paths(cells, start, endpoints):
    visited = set()
    path = []

    def dfs(pos):
        visited.add(pos)
        path.append(pos)

        if pos != start and pos in endpoints:
            yield path.copy()
        else:
            x, y = pos

            for direction, edge in cells[pos].edges.items():
                if edge.state != State.UNKNOWN:
                    continue

                dx, dy = direction.value
                neighbour = (x + dx, y + dy)

                if neighbour not in visited:
                    yield from dfs(neighbour)

        path.pop()
        visited.remove(pos)

    yield from dfs(start)

distribution = Counter(
    sum(1 for _ in find_paths(cells, p, endpoints))
    for p in endpoints
)

print(distribution)