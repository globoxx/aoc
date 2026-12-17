import re
import itertools
import math

from pathlib import Path
import sys

parent_dir = Path(__file__).resolve().parent.parent

if str(parent_dir) not in sys.path:
    sys.path.insert(0, str(parent_dir))

from utils import Board, Point
from collections import Counter, deque

from functools import cache


with open('2026/10/input.txt') as f:
    lines = [line.strip() for line in f.read().strip().splitlines()]

    boards: list[Board] = []
    actual_board_lines = []
    for line in lines:
        if len(line) == 0:
            boards.append(Board(actual_board_lines))
            actual_board_lines = []
        else:
            actual_board_lines.append(line)
    boards.append(Board(actual_board_lines))

    all_sums_paths = []
    for board in boards:
        robots = board.get_positions("@")
        shells = board.get_positions("S")
        walls = board.get_positions("#")

        robots_paths = []
        for robot in robots:
            shortest_path = None
            for shell in shells:
                path = board.get_shortest_path(robot, shell, walls)
                if path and (not shortest_path or len(path) < len(shortest_path)):
                    shortest_path = path
            assert shortest_path is not None

            robots_paths.append(shortest_path)

        sum_paths = sum([len(path) for path in robots_paths])
        all_sums_paths.append(sum_paths)

    solution = math.prod(all_sums_paths)
    print(solution)
    