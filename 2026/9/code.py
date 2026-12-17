import re
import itertools

from pathlib import Path
import sys

parent_dir = Path(__file__).resolve().parent.parent

if str(parent_dir) not in sys.path:
    sys.path.insert(0, str(parent_dir))

from utils import Board, Point
from collections import Counter, deque

from functools import cache

connections = {
    "w": "-FL",
    "e": "-J7",
    "n": "|7F",
    "s": "|LJ"
}

opposite = {
    "n": "s",
    "s": "n",
    "e": "w",
    "w": "e"
}

shapes = {
    "ew": "-",
    "ns": "|",
    "es": "F",
    "sw": "7",
    "en": "L",
    "nw": "J"
}

def get_orthogonal_direction(point1: Point, point2: Point) -> str:
    assert point1.manhattan_distance(point2) == 1

    if point2.x == point1.x - 1:
        return "w"
    if point2.x == point1.x + 1:
        return "e"
    if point2.y == point1.y + 1:
        return "s"
    if point2.y == point1.y - 1:
        return "n"

    raise ValueError

def get_trace(damaged: Point, adjacents: list[Point], board: Board) -> str:
    directions = {get_orthogonal_direction(damaged, adjacent): board.get_at(adjacent) for adjacent in adjacents}
    assert len(directions) > 1

    possible = []
    mandatory = []

    for direction, tile in directions.items():
        if tile in connections[direction]:
            mandatory.append(direction)
            possible.append(direction)
        elif tile == ".":
            possible.append(direction)

    if len(mandatory) == 2:
        return shapes["".join(sorted(mandatory))]

    if len(possible) == 2:
        return shapes["".join(sorted(possible))]

    return "."

def get_next_positions(previous: Point | None, current: Point, board: Board) -> list[Point]:

    current_trace = board.get_at(current)
    all_next_positions = [position for position in board.get_adjacent_positions(current) if position != previous]
    next_positions = []
    for next_position in all_next_positions:
        direction = get_orthogonal_direction(current, next_position)
        opposite_direction = opposite[direction]
        next_trace = board.get_at(next_position)

        if next_trace != "." and next_trace not in connections[direction]:
            continue

        if current_trace != "." and current_trace not in connections[opposite_direction]:
            continue

        next_positions.append(next_position)

    return next_positions


def creates_dead_end(current, candidate, visited):
    if current == start:
        return False

    for neighbor in adjacency[current]:
        if neighbor in visited or neighbor == candidate:
            continue

        available = sum(
            point not in visited or point == start
            for point in adjacency[neighbor]
        )

        if available < 2:
            return True

    return False

def respects_mandatory(previous, current, candidate):
    return mandatory[current].issubset({previous, candidate})

    
with open('2026/9/input.txt') as f:
    lines = [line.strip() for line in f.read().strip().splitlines()]
    
    board = Board(lines)

    costs = {
        "|": 2,
        "-": 3,
        "F": 5,
        "7": 7,
        "L": 11,
        "J": 13
    }

    total_cost = 0

    all_damaged = board.get_positions(".")
    progress = True
    while progress:
        progress = False
        for damaged in all_damaged[:]:
            adjacents = board.get_adjacent_positions(damaged)
            trace = get_trace(damaged, adjacents, board)

            if trace == ".":
                continue

            progress = True

            all_damaged.remove(damaged)
            board.set_at(damaged, trace)

    total_cost = 0

    for point, trace in board.board.items():
        if trace in costs:
            position_factor = 1 + point.y + point.x * 1000
            total_cost += costs[trace] * position_factor

    print(total_cost)

    remaining_damaged = board.get_positions(".")
    print(len(remaining_damaged))

    total_traces = sum(trace != "#" for trace in board.board.values())

    start = next(point for point, trace in board.board.items() if trace in costs)

    path = [start]
    visited = {start}

    stack = [iter(get_next_positions(None, start, board))]

    adjacency = {
        point: get_next_positions(None, point, board)
        for point, trace in board.board.items()
        if trace != "#"
    }

    mandatory = {
        point: {
            neighbor for neighbor in adjacency[point]
            if board.get_at(point) != "."
            or board.get_at(neighbor) != "."
        }
        for point in adjacency
    }

    iterations = 0
    max_depth = 0
    solution = None
    while stack:
        iterations += 1
        if iterations % 100_000 == 0:
            print(
                "Iterations:", iterations,
                "Depth:", len(path),
                "Max depth:", max_depth,
                "Progress:", round(max_depth / total_traces * 100, 2)
            )

        current = path[-1]
        candidate = next(stack[-1], None)

        if candidate is None:
            stack.pop()
            visited.remove(path.pop())
            continue

        if len(path) > 1:
            previous = path[-2]

            if not respects_mandatory(previous, current, candidate):
                continue

        if candidate == start:
            if len(path) == total_traces:
                solution = path.copy()
                break
            continue

        if candidate in visited:
            continue

        if creates_dead_end(current, candidate, visited):
            continue

        path.append(candidate)
        visited.add(candidate)

        stack.append(iter([
            p for p in adjacency[candidate] if p != current
        ]))

        max_depth = max(max_depth, len(path))

    print("Iterations:", iterations)
    print("Solution found:", solution is not None)

