from collections import Counter, defaultdict
from collections.abc import Iterator
from dataclasses import dataclass
from enum import Enum, auto
from pathlib import Path
from typing import ClassVar

Position = tuple[int, int]
Component = set[Position]

class State(Enum):
    UNKNOWN = auto()
    REQUIRED = auto()
    FORBIDDEN = auto()


class Direction(Enum):
    NORTH = (0, -1)
    EAST = (1, 0)
    SOUTH = (0, 1)
    WEST = (-1, 0)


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

costs = {'#': 0, '|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}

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
    pos: Position
    edges: dict[Direction, Edge]

    _shape_cost = {
        frozenset(directions): costs[symbol]
        for symbol, directions in connections.items()
    }

    def neighbours(self) -> Iterator[tuple[Position, Edge]]:
        """Include positions outside the board for boundary edges."""
        x, y = self.pos
        for direction, edge in self.edges.items():
            dx, dy = direction.value
            yield (x + dx, y + dy), edge

    @property
    def cost(self) -> int:
        x, y = self.pos
        directions = frozenset(
            d for d, edge in self.edges.items()
            if edge.state == State.REQUIRED
        )
        return self._shape_cost.get(directions, 0) * (1 + y + 1000 * x)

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


Graph = dict[Position, Cell]


def init_graph(lines: list[str]) -> Graph:
    edges = defaultdict(Edge)

    def edge_key(x: int, y: int, direction: Direction) -> tuple[int, int, Direction]:
        match direction:
            case Direction.NORTH:
                return x, y - 1, S
            case Direction.WEST:
                return x - 1, y, E
            case _:
                return x, y, direction

    cells: Graph = {}
    for y, row in enumerate(lines):
        for x in range(len(row)):
            pos = (x, y)
            cells[pos] = Cell(pos, {d: edges[edge_key(x, y, d)] for d in Direction})

    for cell in cells.values():
        for neighbour, edge in cell.neighbours():
            if neighbour not in cells:
                edge.set_state(State.FORBIDDEN)

        x, y = cell.pos
        symbol = lines[y][x]
        if symbol == '.':
            continue

        for direction, edge in cell.edges.items():
            state = State.REQUIRED if direction in connections[symbol] else State.FORBIDDEN
            edge.set_state(state)

    return cells


def deduce_local(cells: Graph) -> bool:
    updated = False
    for cell in cells.values():
        updated |= cell.deduce()
    return updated


def find_components(cells: Graph, state: State) -> list[Component]:
    visited: set[Position] = set()
    components = []

    for start in cells:
        if start in visited:
            continue

        component: Component = set()
        stack = [start]
        while stack:
            pos = stack.pop()
            if pos in visited:
                continue

            visited.add(pos)
            component.add(pos)
            for neighbour, edge in cells[pos].neighbours():
                if edge.state == state and neighbour in cells:
                    stack.append(neighbour)

        if len(component) > 1:
            components.append(component)

    return components


def deduce_cycles(cells: Graph, trace_count: int) -> bool:
    updated = False
    for component in find_components(cells, State.REQUIRED):
        if len(component) == trace_count:
            continue

        for pos in component:
            for neighbour, edge in cells[pos].neighbours():
                if edge.state == State.UNKNOWN and neighbour in component:
                    updated |= edge.set_state(State.FORBIDDEN)

    return updated


def solve(lines: list[str]) -> int:
    cells = init_graph(lines)
    trace_count = sum(c != '#' for line in lines for c in line)

    while deduce_local(cells) or deduce_cycles(cells, trace_count):
        pass

    return sum(cell.cost for cell in cells.values())


input_path = Path(__file__).with_name("input.txt")
print(solve(input_path.read_text().splitlines()))
