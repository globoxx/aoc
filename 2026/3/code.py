import re
import itertools

from pathlib import Path
import sys

parent_dir = Path(__file__).resolve().parent.parent

if str(parent_dir) not in sys.path:
    sys.path.insert(0, str(parent_dir))

from utils import Board
from utils import Point
from collections import Counter


with open('2026/3/input.txt') as f:
    lines = [line.strip() for line in f.read().strip().splitlines()]

    board = Board(lines)
    squares = []
    positions = board.get_positions("#")
    set_squares = set()
    for i, pos1 in enumerate(positions):
        for pos2 in positions:
            if pos1 == pos2:
                continue
            if pos1.y > pos2.y:
                continue

            for pos3 in positions:
                if pos3 == pos1 or pos3 == pos2:
                    continue
                if pos3.y < pos1.y or pos3.y > pos2.y:
                    continue
                if pos3.x < pos1.x or pos3.x < pos2.x:
                    continue

                if pos1.manhattan_distance(pos3) != pos2.manhattan_distance(pos3):
                    continue

                pos4 = Point(pos2.y - (pos3.y - pos1.y), pos1.x - (pos3.x - pos2.x))
                if pos4 == pos1 or pos4 == pos2 or pos4 == pos3:
                    continue
                if pos4.x < 0 or pos4.x >= board.width or pos4.y < 0 or pos4.y >= board.height:
                    continue 

                if pos1.manhattan_distance(pos2) != pos3.manhattan_distance(pos4):
                    continue

                if board.get_at(pos4) == "#":
                    squares.append((pos1, pos2, pos3, pos4))
        print(str(i) + "/" + str(len(positions)))

    print(len(squares))
    squares_unique = []
    for square in squares:
        permuts = itertools.permutations(square)
        already = False
        for permut in permuts:
            if permut in squares_unique:
                already = True
                break
        if not already:
            squares_unique.append(square)

    print(len(squares_unique))