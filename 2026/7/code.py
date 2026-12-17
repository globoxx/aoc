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


with open('2026/7/input.txt') as f:
    lines = [line.rstrip("\n") for line in f]

    locations_to_find: set[str] = set()
    for line in lines:
        locations_to_find.add(line.split(' ')[0])
        if "between" in line:
            locations_to_find.update([line.split(" and ")[0].split(' ')[-1], line.split(" and ")[1]])
        elif "from" in line:
            locations_to_find.add(line.split(' ')[-1])

    old_nb_locations_to_find = len(locations_to_find)
    locations: dict[str, Point] = {}

    i = 0
    while "X" not in locations:
        for line in lines:
            item = line.split(' ')[0]

            if "between" in line:
                deps = [line.split(" and ")[0].split(' ')[-1], line.split(" and ")[1]]
                if item not in locations and deps[0] in locations and deps[1] in locations:
                    locations[item] = (locations[deps[0]] + locations[deps[1]]) / 2
                    locations_to_find.discard(item)
                elif deps[0] not in locations and item in locations and deps[1] in locations:
                    locations[deps[0]] = locations[item] * 2 - locations[deps[1]]
                    locations_to_find.discard(deps[0])
                elif deps[1] not in locations and item in locations and deps[0] in locations:
                    locations[deps[1]] = locations[item] * 2 - locations[deps[0]]
                    locations_to_find.discard(deps[1])

            elif "from" in line:
                deps = [line.split(' ')[-1]]
                dx = int(line.split(",")[0].split(' ')[-1])
                dy = int(line.split(",")[1].split(' ')[0])
                diff = Point(dy, dx)

                if item not in locations and deps[0] in locations:
                    locations[item] = locations[deps[0]] + diff
                    locations_to_find.discard(item)
                elif deps[0] not in locations and item in locations:
                    locations[deps[0]] = locations[item] - diff
                    locations_to_find.discard(deps[0])

            else:
                if item not in locations:
                    x = int(line.split(",")[0].split(' ')[-1])
                    y = int(line.split(",")[1].split(' ')[0])
                    locations[item] = Point(y, x)
                    locations_to_find.discard(item)

        if len(locations_to_find) == old_nb_locations_to_find:
            # On teste chaque inconnue comme pivot jusqu'à fermer un cycle
            unlocked = False
            for pivot in list(locations_to_find):
                coeff = {pivot: 1.0}
                offset = {pivot: Point(0, 0)}
                changed = True
                while changed and not unlocked:
                    changed = False
                    for line in lines:
                        item = line.split(' ')[0]
                        if "between" in line:
                            d1, d2 = line.split(" and ")[0].split(' ')[-1], line.split(" and ")[1]
                            terms = [(item, 2.0), (d1, -1.0), (d2, -1.0)]
                            o_sum = Point(0, 0)
                        elif "from" in line:
                            d1 = line.split(' ')[-1]
                            dx = int(line.split(",")[0].split(' ')[-1])
                            dy = int(line.split(",")[1].split(' ')[0])
                            terms = [(item, 1.0), (d1, -1.0)]
                            o_sum = Point(dy, dx)
                        else:
                            continue

                        c_sum = 0.0
                        unknown = None
                        for var, w in terms:
                            if var in locations:
                                o_sum = o_sum - locations[var] * w
                            elif var in coeff:
                                c_sum += coeff[var] * w
                                o_sum = o_sum - offset[var] * w
                            elif unknown is None or unknown[0] == var:
                                unknown = (var, w if unknown is None else unknown[1] + w)
                            else:
                                unknown = "TOO_MANY"
                                break

                        if unknown == "TOO_MANY":
                            continue
                        if unknown is None:
                            if abs(c_sum) > 1e-9:
                                locations[pivot] = Point(round(o_sum.y / c_sum), round(o_sum.x / c_sum))
                                locations_to_find.discard(pivot)
                                unlocked = True
                                break
                        else:
                            u_var, u_w = unknown
                            if abs(u_w) > 1e-9:
                                coeff[u_var] = -c_sum / u_w
                                offset[u_var] = Point(o_sum.y / u_w, o_sum.x / u_w)
                                changed = True
                if unlocked:
                    break

            if not unlocked:
                print("Aucun cycle résoluble trouvé")
                break

        old_nb_locations_to_find = len(locations_to_find)
        i += 1

    shovel = locations["SHOVEL"]
    print(f"SHOVEL : {shovel.x},{shovel.y}")
    x = locations["X"]
    print(f"X : {x.x},{x.y}")
