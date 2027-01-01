from dataclasses import dataclass
from enum import Enum, auto
from pathlib import Path
from collections import defaultdict, Counter
from math import comb


class State(Enum):
    UNKNOWN = auto()
    REQUIRED = auto()
    FORBIDDEN = auto()

class Direction(Enum):
    NORTH = (0, -1)
    EAST  = (1, 0)
    SOUTH = (0, 1)
    WEST  = (-1, 0)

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
shape_cost = {
    frozenset(directions): costs[symbol]
    for symbol, directions in connections.items()
}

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

    @property
    def cost(self) -> int:
        directions = frozenset(
            d for d, edge in self.edges.items()
            if edge.state == State.REQUIRED
        )

        return shape_cost.get(directions, 0)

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

Position = tuple[int, int]
Graph = dict[Position, Cell]
Component = set[Position]
        

def init_graph(lines: list[str]) -> dict[tuple[int, int], Cell]:
    width = len(lines[0])
    height = len(lines)    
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

def deduce_local(cells: Graph) -> bool:
    updated = False

    for cell in cells.values():
        updated |= cell.deduce()

    return updated

def find_components(cells: Graph, state: State) -> list[Component]:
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

def deduce_cycles(cells: Graph, trace_count: int) -> bool:
    updated = False

    for component in find_components(cells, State.REQUIRED):
        if len(component) == trace_count:
            continue

        for x, y in component:
            for direction, edge in cells[x, y].edges.items():
                if edge.state != State.UNKNOWN:
                    continue

                dx, dy = direction.value

                if (x + dx, y + dy) in component:
                    updated |= edge.set_state(State.FORBIDDEN)

    return updated

input_path = Path(__file__).with_name("input.txt")
lines = input_path.read_text().splitlines()    


cells = init_graph(lines)
trace_count = sum(c != '#' for line in lines for c in line)

while deduce_local(cells) or deduce_cycles(cells, trace_count):
    pass

total_cost = sum(
    cell.cost * (1 + y + 1000 * x)
    for  (x, y), cell in cells.items()
)

print(total_cost)
