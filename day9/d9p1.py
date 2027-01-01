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