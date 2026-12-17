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

possible_colors = list("roygbv")

def get_min_length(code: str):
    code_length = len(code)
    for length in range(1, code_length):
        subcode = code[:length]
        nb_repeats = code_length // length
        rest = code_length % length
        if code == subcode*nb_repeats + subcode[:rest]:
            return length
    return code_length


def resolve(code):
    counter = Counter(code)
    nb_different_items = len(counter.keys())
    if nb_different_items == 1:
        return 1

    if "?" not in counter.keys():
        return get_min_length(code)

    if nb_different_items == 2:
        return 1

    colors_to_use = [k for k in counter.keys() if k != "?"]
    indexes_with_mark = [i for i in range(len(code)) if code[i] == "?"]
    print(len(indexes_with_mark))
    all_possible_marks = itertools.product(colors_to_use, repeat=len(indexes_with_mark))
    min_length = len(code)
    for marks in all_possible_marks:
        potential_code = list(code)
        for mark, i in zip(marks, indexes_with_mark):
            assert potential_code[i] == "?"
            potential_code[i] = mark
        length = get_min_length(potential_code)
        if length < min_length:
            min_length = length
    return min_length

def check_match(code1, code2):
    newcode = list(code1)
    for i, (c1, c2) in enumerate(zip(code1, code2)):
        if c1 != "?" and c2 != "?" and c1 != c2:
            return False, code1
        if c1 == c2:
            continue
        if c2 == "?":
            continue
        if c1 == "?":
            newcode[i] = c2

    return True, "".join(newcode)


def resolve_2(code):
    code_length = len(code)
    for length in range(1, code_length):
        subcode = code[:length]
        does_match = True
        for i in range(length, code_length, length):
            to_match = code[i:i+length]
            does_match, subcode = check_match(subcode, to_match)
            if not does_match:
                break
        if does_match:
            return length
        
    return code_length
    

with open('2026/4/input.txt') as f:
    barcodes = ["".join([line.strip() for line in f.read().strip()])]

    total = 0
    for code in barcodes:
        length = resolve_2(code)
        print(code)
        print(length)
        total += length

    print(total)
        

