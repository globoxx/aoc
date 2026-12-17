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


with open('2026/8/input.txt') as f:
    lines = [line.strip() for line in f.read().strip().splitlines()]

    seed = lines[0].split(": ")[1]
    start = int(lines[1].split(": ")[1]) + 100000000000000
    length = int(lines[2].split(": ")[1])

    print(seed, start, length)

    n = 0
    bigseed = str(seed)
    while len(bigseed) < start + length:
        to_add = bigseed[n:2*n+1][::-1]
        bigseed += to_add
        n += 1

        if n % 100000 == 0:
            print(len(bigseed) / (start + length))

    password = bigseed[start-1:start-1+length]
    print(password)

    