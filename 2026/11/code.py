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

def make_executable(line:str): 
    if "if" in line:
        line += " else acc"
    return line[6:]

def get_preimages(instruction: str, value: int) -> list[int]:
    if "else acc" in instruction:
        instruction = instruction[:-9]
    if "if" in instruction:
        cond = instruction.split('if')[-1].strip()
        preimages = []

        if " + " in instruction:
            x = value - int(instruction.split(" + ")[-1].split()[0])
        else:
            x = int(instruction.split(" - ")[0].split()[0]) - value

        if eval(cond, {}, {"acc": x}):
            preimages.append(x)

        if not eval(cond, {}, {"acc": value}):
            preimages.append(value)

        return preimages

    elif " - " in instruction:
        return [int(instruction.split(' - ')[0].strip()) - value]
    elif " + " in instruction:
        return [value - int(instruction.split(' + ')[-1].strip())]

    raise ValueError

with open('2026/11/input.txt') as f:
    lines = [line.strip() for line in f.read().strip().splitlines()]

    lines = [make_executable(line) for line in lines]

    acc = 2026
    for line in lines:
        acc = eval(line)

    print(acc)


    values = {2026}
    for i, instruction in enumerate(reversed(lines)):
        new_values = set()

        for value in values:
            new_values.update(get_preimages(instruction, value))

        values = new_values

        if i % 10 == 0:
            print(i / len(lines) * 100)

    print(values)
    