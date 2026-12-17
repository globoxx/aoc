import re
import itertools

from pathlib import Path
import sys

parent_dir = Path(__file__).resolve().parent.parent

if str(parent_dir) not in sys.path:
    sys.path.insert(0, str(parent_dir))

from utils import Board
from utils import Point
from collections import Counter, deque

from functools import cache

def apply_button(n, button: str):
    if button == "[oct]":
        out = int(oct(n)[2:])
    elif button == "[bksp]":
        out = n // 10
    elif "*" in button:
        out = n * int(button[2:-1])
    elif "->" in button:
        origin = button[1]
        dest = button[4]
        out = int(str(n).replace(origin, dest))
    elif "/" in button:
        out = n // int(button[2:-1])
    else:
        if n == 0:
            out = int(button[1:-1])
        else:
            out = int(str(n) + button[1:-1])

    if len(str(out)) > 4:
        return n
    else:
        return out

def apply_ops(n, ops):
    outs = {n}
    file = deque([n])

    while file:
        n = file.popleft()
        for button in ops:
            nouveau_n = apply_button(n, button)
            if nouveau_n not in outs:
                outs.add(nouveau_n)
                file.append(nouveau_n)

    return outs
    
with open('2026/5/input.txt') as f:
    ops = f.read().strip().split()
    print(ops)

    outs = apply_ops(0, ops)
    print(len(outs))
    print(sum(outs))

        

